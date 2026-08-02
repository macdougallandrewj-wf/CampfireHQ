from dataclasses import dataclass
from datetime import datetime, timedelta
import hashlib
import secrets

from fastapi import Cookie, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import get_db
from .models import BrowserSession, Invite, Member

COOKIE_NAME = "campfire_session"
SESSION_DAYS = 60


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class AuthContext:
    member_id: int
    group_id: int
    email: str | None
    is_leader: bool


def create_invite(db: Session, member: Member, *, expires_days: int = 30) -> str:
    raw = secrets.token_urlsafe(32)
    invite = Invite(
        token_hash=hash_token(raw),
        group_id=member.group_id,
        member_id=member.id,
        expires_at=datetime.utcnow() + timedelta(days=expires_days),
    )
    db.add(invite)
    db.flush()
    return raw


def redeem_invite(db: Session, raw_token: str, response: Response) -> AuthContext:
    now = datetime.utcnow()
    invite = db.scalar(select(Invite).where(Invite.token_hash == hash_token(raw_token)))
    if not invite or invite.revoked_at or invite.used_at:
        raise HTTPException(400, "This invitation is invalid or has already been used.")
    if invite.expires_at and invite.expires_at < now:
        raise HTTPException(400, "This invitation has expired.")

    member = db.get(Member, invite.member_id)
    if not member:
        raise HTTPException(404, "Roster member not found.")

    raw_session = secrets.token_urlsafe(36)
    session = BrowserSession(
        token_hash=hash_token(raw_session),
        member_id=member.id,
        expires_at=now + timedelta(days=SESSION_DAYS),
        last_seen_at=now,
    )
    invite.used_at = now
    db.add(session)
    db.flush()

    response.set_cookie(
        COOKIE_NAME,
        raw_session,
        max_age=SESSION_DAYS * 24 * 60 * 60,
        httponly=True,
        secure=True,
        samesite="lax",
        path="/",
    )
    return AuthContext(
        member_id=member.id,
        group_id=member.group_id,
        email=member.email,
        is_leader=(member.role or "").strip().lower() == "leader",
    )


def current_user(
    session_token: str | None = Cookie(default=None, alias=COOKIE_NAME),
    db: Session = Depends(get_db),
) -> AuthContext:
    if not session_token:
        raise HTTPException(401, "Invitation required")

    now = datetime.utcnow()
    session = db.scalar(
        select(BrowserSession).where(
            BrowserSession.token_hash == hash_token(session_token),
            BrowserSession.revoked_at.is_(None),
        )
    )
    if not session or session.expires_at < now:
        raise HTTPException(401, "Session expired")

    member = db.get(Member, session.member_id)
    if not member:
        raise HTTPException(401, "Roster membership not found")

    session.last_seen_at = now
    db.commit()

    return AuthContext(
        member_id=member.id,
        group_id=member.group_id,
        email=member.email,
        is_leader=(member.role or "").strip().lower() == "leader",
    )


def require_group(auth: AuthContext, group_id: int) -> None:
    if auth.group_id != group_id:
        raise HTTPException(403, "You do not have access to this group")


def require_leader(auth: AuthContext) -> None:
    if not auth.is_leader:
        raise HTTPException(403, "Leader access required")


def clear_session(response: Response) -> None:
    response.delete_cookie(COOKIE_NAME, path="/")
