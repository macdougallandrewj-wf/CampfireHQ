from app.invite_auth import AuthContext, hash_token


def test_token_hash_is_stable_and_not_plaintext():
    raw = "private-invite"
    assert hash_token(raw) == hash_token(raw)
    assert hash_token(raw) != raw


def test_leader_flag_is_explicit():
    auth = AuthContext(member_id=1, group_id=1, email="leader@example.com", is_leader=True)
    assert auth.is_leader
