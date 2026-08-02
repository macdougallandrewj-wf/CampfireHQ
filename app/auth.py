from dataclasses import dataclass
import os
from typing import Annotated

import httpx
from fastapi import Depends, Header, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .database import get_db
from .models import Member

SUPABASE_URL = os.getenv("SUPABASE_URL", "").rstrip("/")
SUPABASE_PUBLISHABLE_KEY = os.getenv("SUPABASE_PUBLISHABLE_KEY", "")


@dataclass(frozen=True)
class AuthContext:
    user_id: str
    email: str
    member_ids: frozenset[int]
    group_ids: frozenset[int]
    leader_group_ids: frozenset[int]

    def can_view_group(self, group_id: int) -> bool:
        return group_id in self.group_ids

    def can_manage_group(self, group_id: int) -> bool:
        return group_id in self.leader_group_ids

    def can_update_member(self, group_id: int, member_id: int) -> bool:
        return self.can_manage_group(group_id) or member_id in self.member_ids


def _require_supabase_config() -> None:
    if not SUPABASE_URL or not SUPABASE_PUBLISHABLE_KEY:
        raise HTTPException(
            status_code=503,
            detail="Authentication is not configured. Add SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY.",
        )


def _extract_bearer(authorization: str | None) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Sign in required")
    token = authorization.removeprefix("Bearer ").strip()
    if not token:
        raise HTTPException(status_code=401, detail="Sign in required")
    return token


def _verify_supabase_token(token: str) -> dict:
    _require_supabase_config()
    try:
        response = httpx.get(
            f"{SUPABASE_URL}/auth/v1/user",
            headers={
                "apikey": SUPABASE_PUBLISHABLE_KEY,
                "Authorization": f"Bearer {token}",
            },
            timeout=8.0,
        )
    except httpx.RequestError as exc:
        raise HTTPException(status_code=503, detail="Authentication service unavailable") from exc

    if response.status_code != 200:
        raise HTTPException(status_code=401, detail="Session expired or invalid")
    return response.json()


def get_current_user(
    authorization: Annotated[str | None, Header()] = None,
    db: Session = Depends(get_db),
) -> AuthContext:
    token = _extract_bearer(authorization)
    user = _verify_supabase_token(token)
    email = (user.get("email") or "").strip().lower()
    user_id = str(user.get("id") or "")
    if not email or not user_id:
        raise HTTPException(status_code=401, detail="Authenticated account has no email")

    memberships = list(
        db.scalars(
            select(Member).where(
                Member.email.is_not(None),
                func.lower(Member.email) == email,
            )
        ).all()
    )
    if not memberships:
        raise HTTPException(
            status_code=403,
            detail="This email is not on a Campfire group roster. Ask the group leader to add it.",
        )

    leader_group_ids = {
        member.group_id
        for member in memberships
        if (member.role or "").strip().lower() == "leader"
    }
    return AuthContext(
        user_id=user_id,
        email=email,
        member_ids=frozenset(member.id for member in memberships),
        group_ids=frozenset(member.group_id for member in memberships),
        leader_group_ids=frozenset(leader_group_ids),
    )


def require_group_view(auth: AuthContext, group_id: int) -> None:
    if not auth.can_view_group(group_id):
        raise HTTPException(status_code=403, detail="You do not have access to this group")


def require_group_leader(auth: AuthContext, group_id: int) -> None:
    if not auth.can_manage_group(group_id):
        raise HTTPException(status_code=403, detail="Leader access required")
