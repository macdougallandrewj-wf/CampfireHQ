from datetime import date, timedelta

from app.engine import evaluate_interest, readiness_percent, reminder_plan, transition
from app.models import Chapter, ChapterStatus, Group, RSVP, RSVPStatus


def make_chapter():
    group = Group(name="Test", year_label="Year 1", commitment_threshold=3)
    chapter = Chapter(title="Falls Lake", group=group, status=ChapterStatus.GAUGING_INTEREST)
    return group, chapter


def test_promotes_at_three_commitments():
    _, chapter = make_chapter()
    chapter.rsvps = [
        RSVP(status=RSVPStatus.COMMITTED),
        RSVP(status=RSVPStatus.COMMITTED),
        RSVP(status=RSVPStatus.COMMITTED),
    ]
    assert evaluate_interest(chapter) is True
    assert chapter.status == ChapterStatus.CONFIRMED


def test_invalid_transition_rejected():
    _, chapter = make_chapter()
    try:
        transition(chapter, ChapterStatus.COMPLETED)
    except ValueError:
        pass
    else:
        raise AssertionError("Expected ValueError")


def test_packing_reminder_two_days_before():
    _, chapter = make_chapter()
    chapter.event_date = date.today() + timedelta(days=2)
    chapter.packing_list = "Water, jackets"
    plan = reminder_plan(chapter, date.today())
    assert plan == [{"type": "packing", "days_until": 2}]


def test_readiness_score():
    _, chapter = make_chapter()
    chapter.event_date = date.today()
    chapter.location = "Falls Lake"
    chapter.agenda = "Hike and fire"
    chapter.packing_list = "Water"
    chapter.rsvps = [RSVP(status=RSVPStatus.COMMITTED) for _ in range(3)]
    assert readiness_percent(chapter) == 100
