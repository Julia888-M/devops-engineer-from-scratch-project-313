import json
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

import sentry_sdk
from fastapi import Depends, FastAPI, HTTPException, Query, Response, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, func, select

from database import create_db_and_tables, get_session
from models import Link, LinkCreate, LinkRead, LinkUpdate

sentry_dsn = os.getenv("SENTRY_DSN")
if sentry_dsn:
    sentry_sdk.init(
        dsn=sentry_dsn,
        traces_sample_rate=0,
        send_client_reports=False,
        auto_session_tracking=False,
    )

SessionDep = Annotated[Session, Depends(get_session)]


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Range"],
)


def parse_range(range_param: str | None) -> tuple[int, int] | None:
    if range_param is None:
        return None
    try:
        parsed = json.loads(range_param)
    except json.JSONDecodeError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Некорректный формат range. Ожидается [start, end]",
        ) from exc

    if (
        not isinstance(parsed, list)
        or len(parsed) != 2
        or not all(isinstance(x, int) and not isinstance(x, bool) for x in parsed)
        or parsed[0] < 0
        or parsed[1] < parsed[0]
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="range должен содержать два неотрицательных целых числа",
        )
    return parsed[0], parsed[1]


@app.get("/ping", response_class=PlainTextResponse)
def ping():
    return "pong"


@app.get("/sentry-debug")
async def trigger_error():
    return 1 / 0


@app.get("/api/links", response_model=list[LinkRead])
def list_links(
    response: Response,
    session: SessionDep,
    range_param: Annotated[str | None, Query(alias="range")] = None,
) -> list[LinkRead]:
    total = session.exec(select(func.count()).select_from(Link)).one()
    parsed_range = parse_range(range_param)

    query = select(Link).order_by(Link.id)  # type: ignore[arg-type]

    if parsed_range is not None:
        start, end = parsed_range
        limit = end - start
        links = session.exec(query.offset(start).limit(limit)).all()
        actual_end = start + len(links)
        response.headers["Content-Range"] = f"links {start}-{actual_end}/{total}"
    else:
        links = session.exec(query).all()
        response.headers["Content-Range"] = f"links 0-{len(links)}/{total}"

    return [LinkRead.from_db(link) for link in links]


@app.post("/api/links", response_model=LinkRead, status_code=status.HTTP_201_CREATED)
def create_link(
    payload: LinkCreate,
    session: SessionDep,
) -> LinkRead:
    link = Link(
        original_url=str(payload.original_url),
        short_name=payload.short_name,
    )
    session.add(link)
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ссылка с таким short_name уже существует",
        ) from exc
    session.refresh(link)
    return LinkRead.from_db(link)


@app.get("/api/links/{link_id}", response_model=LinkRead)
def get_link(link_id: int, session: SessionDep) -> LinkRead:
    link = session.get(Link, link_id)
    if not link:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ссылка не найдена",
        )
    return LinkRead.from_db(link)


@app.put("/api/links/{link_id}", response_model=LinkRead)
def update_link(
    link_id: int,
    payload: LinkUpdate,
    session: SessionDep,
) -> LinkRead:
    link = session.get(Link, link_id)
    if not link:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ссылка не найдена",
        )

    link.original_url = str(payload.original_url)
    link.short_name = payload.short_name
    session.add(link)
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ссылка с таким short_name уже существует",
        ) from exc
    session.refresh(link)
    return LinkRead.from_db(link)


@app.delete("/api/links/{link_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_link(link_id: int, session: SessionDep) -> Response:
    link = session.get(Link, link_id)
    if not link:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ссылка не найдена",
        )
    session.delete(link)
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.get("/r/{short_name}")
def redirect_to_original(
    short_name: str,
    session: SessionDep,
) -> RedirectResponse:
    statement = select(Link).where(Link.short_name == short_name)
    link = session.exec(statement).first()
    if not link:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ссылка не найдена",
        )
    return RedirectResponse(url=link.original_url, status_code=status.HTTP_302_FOUND)


public_dir = Path(__file__).parent / "public"
if public_dir.exists():
    app.mount("/", StaticFiles(directory=public_dir, html=True), name="static")
