import os
from datetime import datetime, timezone
from pydantic import HttpUrl
from sqlmodel import Field, SQLModel


class LinkBase(SQLModel):
    original_url: str
    short_name: str = Field(index=True, unique=True, min_length=1)


class Link(LinkBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class LinkCreate(SQLModel):
    original_url: HttpUrl
    short_name: str = Field(min_length=1)


class LinkUpdate(SQLModel):
    original_url: HttpUrl
    short_name: str = Field(min_length=1)


class LinkRead(SQLModel):
    id: int
    original_url: str
    short_name: str
    short_url: str

    @classmethod
    def from_db(cls, link: Link) -> "LinkRead":
        base_url = os.getenv("BASE_URL", "http://localhost:8080").rstrip("/")
        return cls(
            id=link.id,  # type: ignore[arg-type]
            original_url=link.original_url,
            short_name=link.short_name,
            short_url=f"{base_url}/r/{link.short_name}",
        )
