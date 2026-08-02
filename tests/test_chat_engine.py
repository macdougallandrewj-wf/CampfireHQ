from app.models import RSVPStatus


def test_rsvp_status_values_used_by_chat():
    assert RSVPStatus.COMMITTED.value == "committed"
    assert RSVPStatus.MAYBE.value == "maybe"
    assert RSVPStatus.NOT_ATTENDING.value == "not_attending"
