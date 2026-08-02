from datetime import date

from .models import Chapter, ChapterStatus, RSVPStatus


ALLOWED_TRANSITIONS = {
    ChapterStatus.DRAFT: {ChapterStatus.GAUGING_INTEREST, ChapterStatus.ARCHIVED, ChapterStatus.CANCELLED},
    ChapterStatus.GAUGING_INTEREST: {ChapterStatus.CONFIRMED, ChapterStatus.ARCHIVED, ChapterStatus.CANCELLED},
    ChapterStatus.CONFIRMED: {ChapterStatus.PLANNING, ChapterStatus.CANCELLED},
    ChapterStatus.PLANNING: {ChapterStatus.READY, ChapterStatus.CANCELLED},
    ChapterStatus.READY: {ChapterStatus.COMPLETED, ChapterStatus.CANCELLED},
    ChapterStatus.COMPLETED: {ChapterStatus.ARCHIVED},
    ChapterStatus.ARCHIVED: set(),
    ChapterStatus.CANCELLED: set(),
}


def transition(chapter: Chapter, target: ChapterStatus) -> Chapter:
    if target not in ALLOWED_TRANSITIONS[chapter.status]:
        raise ValueError(f"Invalid transition: {chapter.status} -> {target}")
    chapter.status = target
    return chapter


def committed_count(chapter: Chapter) -> int:
    return sum(1 for rsvp in chapter.rsvps if rsvp.status == RSVPStatus.COMMITTED)


def evaluate_interest(chapter: Chapter) -> bool:
    """Promote a chapter after the group's commitment threshold is reached."""
    threshold = chapter.group.commitment_threshold
    if chapter.status == ChapterStatus.GAUGING_INTEREST and committed_count(chapter) >= threshold:
        chapter.status = ChapterStatus.CONFIRMED
        return True
    return False


def reminder_plan(chapter: Chapter, today: date) -> list[dict]:
    if chapter.event_date is None or chapter.status in {ChapterStatus.CANCELLED, ChapterStatus.ARCHIVED}:
        return []

    days_until = (chapter.event_date - today).days
    reminders: list[dict] = []

    substantial_prep = bool(chapter.meal_plan or chapter.agenda)
    bring_items = bool(chapter.packing_list)

    if substantial_prep and days_until == 7:
        reminders.append({"type": "prep", "days_until": days_until})
    if bring_items and days_until == 2:
        reminders.append({"type": "packing", "days_until": days_until})
    if not bring_items and days_until == 1:
        reminders.append({"type": "final", "days_until": days_until})

    return reminders


def readiness_percent(chapter: Chapter) -> int:
    checks = [
        chapter.event_date is not None,
        bool(chapter.location),
        committed_count(chapter) >= chapter.group.commitment_threshold,
        bool(chapter.agenda),
        bool(chapter.packing_list) or chapter.status in {ChapterStatus.READY, ChapterStatus.COMPLETED},
    ]
    return round(sum(checks) / len(checks) * 100)
