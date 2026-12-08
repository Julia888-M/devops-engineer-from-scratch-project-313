import os
from contextlib import asynccontextmanager

import sentry_sdk
from fastapi import Depends, FastAPI, HTTPException, Response, status
from fastapi.responses import PlainTextResponse, RedirectResponse
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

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


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/ping", response_class=PlainTextResponse)
def ping():
    return "pong"


@app.get("/sentry-debug")
async def trigger_error():
    return 1 / 0


@app.get("/api/links", response_model=list[LinkRead])
def list_links(session: Session = Depends(get_session)) -> list[LinkRead]:
    links = session.exec(select(Link)).all()
    return [LinkRead.from_db(link) for link in links]


@app.post("/api/links", response_model=LinkRead, status_code=status.HTTP_201_CREATED)
def create_link(
    payload: LinkCreate,
    session: Session = Depends(get_session),
) -> LinkRead:
    link = Link(
        original_url=str(payload.original_url),
        short_name=payload.short_name,
    )
    session.add(link)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ссылка с таким short_name уже существует",
        )
    session.refresh(link)
    return LinkRead.from_db(link)


@app.get("/api/links/{link_id}", response_model=LinkRead)
def get_link(link_id: int, session: Session = Depends(get_session)) -> LinkRead:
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
    session: Session = Depends(get_session),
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
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ссылка с таким short_name уже существует",
        )
    session.refresh(link)
    return LinkRead.from_db(link)


@app.delete("/api/links/{link_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_link(link_id: int, session: Session = Depends(get_session)) -> Response:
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
    session: Session = Depends(get_session),
) -> RedirectResponse:
    statement = select(Link).where(Link.short_name == short_name)
    link = session.exec(statement).first()
    if not link:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ссылка не найдена",
        )
    return RedirectResponse(url=link.original_url, status_code=status.HTTP_302_FOUND)