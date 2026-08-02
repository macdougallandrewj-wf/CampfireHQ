from datetime import date, datetime
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from .invite_auth import AuthContext, clear_session, create_invite, current_user, redeem_invite, require_group, require_leader
from .engine import committed_count, evaluate_interest, readiness_percent, reminder_plan, transition
from .chat_engine import answer_chat
from .models import AfterActionReview, Chapter, ChapterStatus, Group, Member, RSVP, Signal
from .schemas import ChatRequest, ChapterCreate, ChapterRead, ChapterUpdate, GroupCreate, GroupRead, MemberCreate, MemberRead, RSVPUpdate, ReviewCreate

BASE_DIR = Path(__file__).resolve().parent
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Campfire Pilot", version="0.6.3")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")


def add_signal(db: Session, group_id: int, kind: str, message: str) -> None:
    db.add(Signal(group_id=group_id, kind=kind, message=message))


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/invite/{token}", response_class=HTMLResponse)
def invite_page(token: str, request: Request):
    return templates.TemplateResponse(
        request=request,
        name="invite.html",
        context={"token": token},
    )


@app.post("/auth/redeem/{token}")
def redeem(token: str, response: Response, db: Session = Depends(get_db)):
    auth = redeem_invite(db, token, response)
    db.commit()
    return {"ok": True, "group_id": auth.group_id, "is_leader": auth.is_leader}


@app.get("/auth/me")
def me(auth: AuthContext = Depends(current_user)):
    return {
        "member_id": auth.member_id,
        "group_id": auth.group_id,
        "email": auth.email,
        "is_leader": auth.is_leader,
    }


@app.post("/chat")
def chat(
    payload: ChatRequest,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(current_user),
):
    return answer_chat(db, auth, payload.message)


@app.post("/auth/logout")
def logout(response: Response):
    clear_session(response)
    return {"ok": True}


@app.post("/groups", response_model=GroupRead)
def create_group(payload: GroupCreate, db: Session = Depends(get_db)):
    group = Group(**payload.model_dump())
    db.add(group)
    db.flush()
    add_signal(db, group.id, "group_created", f"{group.name} joined Campfire.")
    db.commit()
    db.refresh(group)
    return group


@app.get("/groups", response_model=list[GroupRead])
def list_groups(db: Session = Depends(get_db), auth: AuthContext = Depends(current_user)):
    group = db.get(Group, auth.group_id)
    return [group] if group else []


@app.post("/groups/{group_id}/members/{member_id}/invite")
def issue_invite(
    group_id: int,
    member_id: int,
    request: Request,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(current_user),
):
    require_group(auth, group_id)
    require_leader(auth)
    member = db.get(Member, member_id)
    if not member or member.group_id != group_id:
        raise HTTPException(404, "Member not found")
    raw = create_invite(db, member)
    db.commit()
    base = str(request.base_url).rstrip("/")
    return {"invite_url": f"{base}/invite/{raw}"}


@app.get("/groups/{group_id}/members", response_model=list[MemberRead])
def list_members(group_id: int, db: Session = Depends(get_db), auth: AuthContext = Depends(current_user)):
    require_group(auth, group_id)
    return list(db.scalars(select(Member).where(Member.group_id == group_id).order_by(Member.id)).all())


@app.post("/groups/{group_id}/members", response_model=MemberRead)
def create_member(group_id: int, payload: MemberCreate, db: Session = Depends(get_db), auth: AuthContext = Depends(current_user)):
    require_group(auth, group_id)
    require_leader(auth)
    group = db.get(Group, group_id)
    if not group:
        raise HTTPException(404, "Group not found")
    member = Member(group_id=group_id, **payload.model_dump())
    db.add(member)
    db.flush()
    add_signal(db, group_id, "family_joined", f"{member.dad_name} and {member.daughter_name} joined the group.")
    db.commit()
    db.refresh(member)
    return member


@app.post("/groups/{group_id}/chapters", response_model=ChapterRead)
def create_chapter(group_id: int, payload: ChapterCreate, db: Session = Depends(get_db), auth: AuthContext = Depends(current_user)):
    require_group(auth, group_id)
    require_leader(auth)
    group = db.get(Group, group_id)
    if not group:
        raise HTTPException(404, "Group not found")
    chapter = Chapter(group_id=group_id, **payload.model_dump(), status=ChapterStatus.GAUGING_INTEREST)
    db.add(chapter)
    db.flush()
    for member in group.members:
        db.add(RSVP(chapter_id=chapter.id, member_id=member.id))
    add_signal(db, group_id, "chapter_created", f"Campfire created “{chapter.title}” and is gauging interest.")
    db.commit()
    db.refresh(chapter)
    return chapter


@app.get("/chapters/{chapter_id}")
def chapter_detail(chapter_id: int, db: Session = Depends(get_db), auth: AuthContext = Depends(current_user)):
    chapter = db.get(Chapter, chapter_id)
    if not chapter:
        raise HTTPException(404, "Chapter not found")
    require_group(auth, chapter.group_id)
    return {
        "id": chapter.id,
        "title": chapter.title,
        "description": chapter.description,
        "status": chapter.status.value,
        "event_date": chapter.event_date,
        "start_time": chapter.start_time,
        "location": chapter.location,
        "packing_list": chapter.packing_list,
        "agenda": chapter.agenda,
        "committed_count": committed_count(chapter),
        "rsvps": [
            {
                "member_id": r.member_id,
                "dad_name": r.member.dad_name,
                "daughter_name": r.member.daughter_name,
                "status": r.status.value,
            }
            for r in chapter.rsvps
        ],
    }



@app.put("/chapters/{chapter_id}", response_model=ChapterRead)
def update_chapter(
    chapter_id: int,
    payload: ChapterUpdate,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(current_user),
):
    chapter = db.get(Chapter, chapter_id)
    if not chapter:
        raise HTTPException(404, "Chapter not found")
    require_group(auth, chapter.group_id)
    require_leader(auth)

    changes = payload.model_dump(exclude_unset=True)
    for field, value in changes.items():
        setattr(chapter, field, value)

    add_signal(
        db,
        chapter.group_id,
        "chapter_updated",
        f"Campfire updated “{chapter.title}”.",
    )
    db.commit()
    db.refresh(chapter)
    return chapter


@app.post("/chapters/{chapter_id}/transition/{target}", response_model=ChapterRead)
def transition_chapter(chapter_id: int, target: ChapterStatus, db: Session = Depends(get_db), auth: AuthContext = Depends(current_user)):
    chapter = db.get(Chapter, chapter_id)
    if not chapter:
        raise HTTPException(404, "Chapter not found")
    require_group(auth, chapter.group_id)
    require_leader(auth)
    try:
        transition(chapter, target)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    add_signal(db, chapter.group_id, "chapter_updated", f"“{chapter.title}” moved to {target.value.replace('_', ' ')}.")
    db.commit()
    db.refresh(chapter)
    return chapter


@app.put("/chapters/{chapter_id}/rsvps/{member_id}")
def update_rsvp(chapter_id: int, member_id: int, payload: RSVPUpdate, db: Session = Depends(get_db), auth: AuthContext = Depends(current_user)):
    rsvp = db.scalar(select(RSVP).where(RSVP.chapter_id == chapter_id, RSVP.member_id == member_id))
    if not rsvp:
        raise HTTPException(404, "RSVP not found")
    require_group(auth, rsvp.chapter.group_id)
    if not auth.is_leader and auth.member_id != member_id:
        raise HTTPException(403, "You can update only your own family's RSVP")
    rsvp.status = payload.status
    promoted = evaluate_interest(rsvp.chapter)
    add_signal(db, rsvp.chapter.group_id, "rsvp_received", f"{rsvp.member.dad_name} marked {payload.status.value.replace('_', ' ')} for “{rsvp.chapter.title}”.")
    if promoted:
        add_signal(db, rsvp.chapter.group_id, "chapter_confirmed", f"Three families committed. “{rsvp.chapter.title}” is on.")
    db.commit()
    return {"status": rsvp.status, "chapter_promoted": promoted, "chapter_status": rsvp.chapter.status}


@app.post("/chapters/{chapter_id}/reviews")
def add_review(chapter_id: int, payload: ReviewCreate, db: Session = Depends(get_db), auth: AuthContext = Depends(current_user)):
    chapter = db.get(Chapter, chapter_id)
    if not chapter:
        raise HTTPException(404, "Chapter not found")
    require_group(auth, chapter.group_id)
    review = AfterActionReview(chapter_id=chapter_id, **payload.model_dump())
    db.add(review)
    add_signal(db, chapter.group_id, "memory_captured", f"A memory was added to “{chapter.title}”.")
    db.commit()
    return {"id": review.id, "saved": True}


@app.get("/groups/{group_id}/signals")
def list_signals(group_id: int, db: Session = Depends(get_db), auth: AuthContext = Depends(current_user)):
    require_group(auth, group_id)
    signals = list(db.scalars(select(Signal).where(Signal.group_id == group_id).order_by(Signal.created_at.desc()).limit(12)).all())
    return [
        {"id": s.id, "kind": s.kind, "message": s.message, "created_at": s.created_at.strftime("%b %-d, %I:%M %p")}
        for s in signals
    ]


@app.get("/groups/{group_id}/dashboard")
def dashboard(group_id: int, db: Session = Depends(get_db), auth: AuthContext = Depends(current_user)):
    require_group(auth, group_id)
    group = db.get(Group, group_id)
    if not group:
        raise HTTPException(404, "Group not found")

    upcoming = sorted(
        [c for c in group.chapters if c.event_date and c.event_date >= date.today() and c.status != ChapterStatus.CANCELLED],
        key=lambda c: c.event_date,
    )
    completed = [c for c in group.chapters if c.status == ChapterStatus.COMPLETED]
    next_chapter = upcoming[0] if upcoming else None
    handled_signals = sum(1 for s in group.signals if s.kind in {"rsvp_received", "chapter_created", "chapter_confirmed", "memory_captured"})

    return {
        "group": group.name,
        "next_chapter": None if not next_chapter else {
            "id": next_chapter.id,
            "title": next_chapter.title,
            "date": next_chapter.event_date,
            "days_until": (next_chapter.event_date - date.today()).days,
            "location": next_chapter.location,
            "readiness_percent": readiness_percent(next_chapter),
            "reminders_due": reminder_plan(next_chapter, date.today()),
        },
        "journey": {
            "chapters_completed": len(completed),
            "memories_captured": sum(len(c.reviews) for c in group.chapters),
        },
        "metrics": {
            "leader_messages_avoided": handled_signals,
            "hours_returned_estimate": round(handled_signals * 2.5 / 60, 1),
        },
        "upcoming": [
            {"id": c.id, "title": c.title, "date": c.event_date, "location": c.location, "status": c.status.value}
            for c in upcoming[:5]
        ],
    }
