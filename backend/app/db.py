from datetime import datetime, timezone
from sqlalchemy import ForeignKey, UniqueConstraint, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker
from . import config

engine = create_engine(config.DATABASE_URL, pool_pre_ping=True)
Session = sessionmaker(engine)

class Base(DeclarativeBase):
    pass

class Review(Base):
    __tablename__ = "reviews"
    __table_args__ = (UniqueConstraint("repo", "pr", "sha"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    repo: Mapped[str]
    pr: Mapped[int]
    sha: Mapped[str]
    installation_id: Mapped[int]
    status: Mapped[str] = mapped_column(default="queued")
    seconds: Mapped[float | None]
    error: Mapped[str | None]
    created: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))
    comments: Mapped[list["Comment"]] = relationship(cascade="all, delete-orphan")

class Comment(Base):
    __tablename__ = "comments"
    id: Mapped[int] = mapped_column(primary_key=True)
    review_id: Mapped[int] = mapped_column(ForeignKey("reviews.id"))
    path: Mapped[str]
    line: Mapped[int]
    severity: Mapped[str]
    body: Mapped[str]
