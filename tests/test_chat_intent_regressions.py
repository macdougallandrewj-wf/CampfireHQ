def test_attendance_question_is_not_first_person_rsvp():
    message = "who's coming?"
    assert "i'm in" not in message
    assert "count me in" not in message


def test_correction_sentence_does_not_match_explicit_commitment():
    message = "wait, i'm not coming, i want to know who's coming"
    positive_phrases = ["i'm in", "count me in", "we're in", "mark us coming"]
    assert not any(phrase in message for phrase in positive_phrases)
