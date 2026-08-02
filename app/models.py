from __future__ import annotations

from datetime import date, datetime
from enum import Enum
from typing import Optional

from sqlalchemy import Date, DateTime, Enum as SAEnum, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class ChapterStatus(str, Enum):
    DRAFT = "draft"
    GAUGING_INTEREST = "gauging_interest"
    CONFIRMED = "confirmed"
    PLANNING = "planning"
    READY = "ready"
    COMPLETED = "completed"
    ARCHIVED = "archived"
    CANCELLED = "cancelled"


class RSVPStatus(str, Enum):
    COMMITTED = "committed"
    INTERESTED = "interested"
    MAYBE = "maybe"
    NOT_ATTENDING = "not_attending"
    NO_RESPONSE = "no_response"


class Group(Base):
    __tablename__ = "groups"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True)
    year_label: Mapped[str] = mapped_column(String(80))
    location: Mapped[str] = mapped_column(String(160), default="Wake Forest, NC")
    monthly_activity_limit: Mapped[int] = mapped_column(Integer, default=1)
    commitment_threshold: Mapped[int] = mapped_column(Integer, default=3)

    members: Mapped[list[Member]] = relationship(back_populates="group", cascade="all, delete-orphan")
    chapters: Mapped[list[Chapter]] = relationship(back_populates="group", cascade="all, delete-orphan")
    signals: Mapped[list[Signal]] = relationship(back_populates="group", cascade="all, delete-orphan")


class Member(Base):
    __tablename__ = "members"

    id: Mapped[int] = mapped_column(primary_key=True)
    group_id: Mapped[int] = mapped_column(ForeignKey("groups.id"))
    dad_name: Mapped[str] = mapped_column(String(120))
    dad_guide_name: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    daughter_name: Mapped[str] = mapped_column(String(120))
    daughter_guide_name: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    email: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    phone: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    role: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    recurring_availability: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    recurring_conflicts: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    interests: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    group: Mapped[Group] = relationship(back_populates="members")
    rsvps: Mapped[list[RSVP]] = relationship(back_populates="member", cascade="all, delete-orphan")


class Chapter(Base):
    __tablename__ = "chapters"

    id: Mapped[int] = mapped_column(primary_key=True)
    group_id: Mapped[int] = mapped_column(ForeignKey("groups.id"))
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    source: Mapped[str] = mapped_column(String(80), default="group")
    status: Mapped[ChapterStatus] = mapped_column(SAEnum(ChapterStatus), default=ChapterStatus.DRAFT)
    event_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    start_time: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    location: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    packing_list: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    meal_plan: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    agenda: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    official_y_guides_event: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    group: Mapped[Group] = relationship(back_populates="chapters")
    rsvps: Mapped[list[RSVP]] = relationship(back_populates="chapter", cascade="all, delete-orphan")
    reviews: Mapped[list[AfterActionReview]] = relationship(back_populates="chapter", cascade="all, delete-orphan")


class RSVP(Base):
    __tablename__ = "rsvps"
    __table_args__ = (UniqueConstraint("chapter_id", "member_id", name="uq_chapter_member"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    chapter_id: Mapped[int] = mapped_column(ForeignKey("chapters.id"))
    member_id: Mapped[int] = mapped_column(ForeignKey("members.id"))
    status: Mapped[RSVPStatus] = mapped_column(SAEnum(RSVPStatus), default=RSVPStatus.NO_RESPONSE)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    chapter: Mapped[Chapter] = relationship(back_populates="rsvps")
    member: Mapped[Member] = relationship(back_populates="rsvps")


class AfterActionReview(Base):
    __tablename__ = "after_action_reviews"

    id: Mapped[int] = mapped_column(primary_key=True)
    chapter_id: Mapped[int] = mapped_column(ForeignKey("chapters.id"))
    submitted_by: Mapped[str] = mapped_column(String(120))
    highlight: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    change_next_time: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    funny_moment: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    kids_favorite: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    chapter: Mapped[Chapter] = relationship(back_populates="reviews")


class Signal(Base):
    __tablename__ = "signals"

    id: Mapped[int] = mapped_column(primary_key=True)
    group_id: Mapped[int] = mapped_column(ForeignKey("groups.id"))
    kind: Mapped[str] = mapped_column(String(80))
    message: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    group: Mapped[Group] = relationship(back_populates="signals")


class Invite(Base):
    __tablename__ = "invites"

    id: Mapped[int] = mapped_column(primary_key=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    group_id: Mapped[int] = mapped_column(ForeignKey("groups.id"), index=True)
    member_id: Mapped[int] = mapped_column(ForeignKey("members.id"), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    used_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class BrowserSession(Base):
    __tablename__ = "browser_sessions"

    id: Mapped[int] = mapped_column(primary_key=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    member_id: Mapped[int] = mapped_column(ForeignKey("members.id"), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    expires_at: Mapped[datetime] = mapped_column(DateTime)
    last_seen_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
