from __future__ import annotations

from datetime import date
import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from .engine import evaluate_interest
from .models import Chapter, ChapterStatus, Group, Member, RSVP, RSVPStatus, Signal
from .invite_auth import AuthContext


def _next_chapter(group: Group) -> Chapter | None:
    upcoming = [
        chapter
        for chapter in group.chapters
        if chapter.event_date
        and chapter.event_date >= date.today()
        and chapter.status != ChapterStatus.CANCELLED
    ]
    return sorted(upcoming, key=lambda chapter: chapter.event_date)[0] if upcoming else None


def _format_people(chapter: Chapter, status: RSVPStatus) -> list[str]:
    return [
        f"{rsvp.member.dad_name} + {rsvp.member.daughter_name}"
        for rsvp in chapter.rsvps
        if rsvp.status == status
    ]


def _set_own_rsvp(
    db: Session,
    auth: AuthContext,
    chapter: Chapter,
    status: RSVPStatus,
) -> dict:
    rsvp = db.scalar(
        select(RSVP).where(
            RSVP.chapter_id == chapter.id,
            RSVP.member_id == auth.member_id,
        )
    )
    if not rsvp:
        return {
            "reply": "I couldn't find your family's RSVP for this Chapter.",
            "action": None,
        }

    rsvp.status = status
    promoted = evaluate_interest(chapter)
    label = {
        RSVPStatus.COMMITTED: "coming",
        RSVPStatus.MAYBE: "maybe",
        RSVPStatus.NOT_ATTENDING: "not attending",
    }.get(status, status.value.replace("_", " "))

    db.add(
        Signal(
            group_id=chapter.group_id,
            kind="rsvp_received",
            message=f"{rsvp.member.dad_name} marked {label} for “{chapter.title}”.",
        )
    )
    if promoted:
        db.add(
            Signal(
                group_id=chapter.group_id,
                kind="chapter_confirmed",
                message=f"Three families committed. “{chapter.title}” is on.",
            )
        )
    db.commit()
    return {
        "reply": f"Got it. I marked your family as {label} for {chapter.title}.",
        "action": "rsvp_updated",
        "chapter_promoted": promoted,
    }


def answer_chat(
    db: Session,
    auth: AuthContext,
    message: str,
) -> dict:
    normalized = re.sub(r"\s+", " ", message.strip().lower())
    group = db.get(Group, auth.group_id)
    if not group:
        return {"reply": "I couldn't find your group.", "action": None}

    chapter = _next_chapter(group)

    db.add(
        Signal(
            group_id=group.id,
            kind="question_received",
            message=f"Campfire received a question from member {auth.member_id}.",
        )
    )

    if not normalized:
        reply = "Ask me what's next, who's coming, what to bring, or update your RSVP."
        action = None

    # Questions are checked before RSVP statements so “Who’s coming?”
    # cannot accidentally change an RSVP.
    elif any(phrase in normalized for phrase in [
        "who's coming",
        "who is coming",
        "whos coming",
        "who's in",
        "who is in",
        "who has responded",
    ]):
        if not chapter:
            reply = "There isn't an upcoming Chapter yet."
        else:
            coming = _format_people(chapter, RSVPStatus.COMMITTED)
            maybe = _format_people(chapter, RSVPStatus.MAYBE)
            waiting = _format_people(chapter, RSVPStatus.NO_RESPONSE)
            parts = [
                f"{len(coming)} families are coming to {chapter.title}.",
                ("Coming: " + ", ".join(coming) + ".") if coming else "No firm commitments yet.",
            ]
            if maybe:
                parts.append("Maybe: " + ", ".join(maybe) + ".")
            if waiting:
                parts.append(f"Still waiting on {len(waiting)}.")
            reply = " ".join(parts)
        action = "attendance_summary"

    elif any(phrase in normalized for phrase in [
        "what to bring",
        "bring anything",
        "packing list",
        "what should i bring",
    ]):
        if not chapter:
            reply = "There isn't an upcoming Chapter with a packing list yet."
        elif chapter.packing_list:
            reply = f"For {chapter.title}, bring: {chapter.packing_list}."
        else:
            reply = (
                f"Nothing special is listed for {chapter.title}. "
                "Just show up ready for a good time. Shoes remain strongly encouraged."
            )
        action = "packing_list"

    elif any(phrase in normalized for phrase in [
        "when is",
        "what time",
        "where is",
        "when and where",
        "what's next",
        "what is next",
        "next chapter",
        "upcoming",
    ]):
        if not chapter:
            reply = "Nothing is scheduled yet. The calendar is enjoying a rare quiet moment."
        else:
            day = chapter.event_date.strftime("%A, %B %-d")
            time = chapter.start_time or "time TBD"
            location = chapter.location or "location TBD"
            reply = f"Next up is {chapter.title} on {day} at {time}, at {location}."
        action = "next_chapter"

    elif any(phrase in normalized for phrase in [
        "agenda",
        "what are we doing",
        "plan for",
        "what's the plan",
        "whats the plan",
    ]):
        if not chapter:
            reply = "There isn't an upcoming Chapter yet."
        elif chapter.agenda:
            reply = f"The plan for {chapter.title}: {chapter.agenda}"
        else:
            reply = f"No agenda is posted yet for {chapter.title}."
        action = "agenda"

    elif any(phrase in normalized for phrase in [
        "how many days",
        "countdown",
        "days until",
    ]):
        if not chapter:
            reply = "There isn't an upcoming Chapter to count down to."
        else:
            days = (chapter.event_date - date.today()).days
            reply = f"{chapter.title} is {days} day{'s' if days != 1 else ''} away."
        action = "countdown"

    elif any(phrase in normalized for phrase in [
        "help",
        "what can you do",
        "commands",
    ]):
        reply = (
            "Try: “What’s next?”, “Who’s coming?”, “What should I bring?”, "
            "“What’s the plan?”, “I’m in”, “Maybe”, or “We can’t make it.”"
        )
        action = "help"

    # RSVP updates require an explicit first-person instruction.
    elif re.search(
        r"\b(i'?m in|i am in|count me in|we'?re in|we are in|"
        r"we can make it|i can make it|mark us coming|mark me coming)\b",
        normalized,
    ):
        if not chapter:
            return {"reply": "There isn't an upcoming Chapter to RSVP for yet.", "action": None}
        return _set_own_rsvp(db, auth, chapter, RSVPStatus.COMMITTED)

    elif re.search(
        r"\b(i can'?t make it|i cannot make it|we can'?t make it|"
        r"we cannot make it|we'?re out|we are out|mark us not attending|"
        r"mark me not attending)\b",
        normalized,
    ):
        if not chapter:
            return {"reply": "There isn't an upcoming Chapter to RSVP for yet.", "action": None}
        return _set_own_rsvp(db, auth, chapter, RSVPStatus.NOT_ATTENDING)

    elif re.search(
        r"\b(i'?m a maybe|i am a maybe|we'?re a maybe|we are a maybe|"
        r"mark us maybe|mark me maybe|we are tentative|i am tentative)\b",
        normalized,
    ):
        if not chapter:
            return {"reply": "There isn't an upcoming Chapter to RSVP for yet.", "action": None}
        return _set_own_rsvp(db, auth, chapter, RSVPStatus.MAYBE)

    else:
        reply = (
            "I can help with the next Chapter, attendance, countdown, agenda, packing list, "
            "or your RSVP. Try “What’s next?”"
        )
        action = "fallback"

    db.add(
        Signal(
            group_id=group.id,
            kind="question_answered",
            message="Campfire answered a group question without involving the leader.",
        )
    )
    db.commit()
    return {"reply": reply, "action": action}

