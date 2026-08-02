from app.auth import AuthContext


def context(*, member_ids=(1,), group_ids=(10,), leader_group_ids=()):
    return AuthContext(
        user_id="user-1",
        email="dad@example.com",
        member_ids=frozenset(member_ids),
        group_ids=frozenset(group_ids),
        leader_group_ids=frozenset(leader_group_ids),
    )


def test_member_can_view_only_joined_group():
    auth = context(group_ids=(10,))
    assert auth.can_view_group(10)
    assert not auth.can_view_group(11)


def test_member_can_update_only_own_member_record():
    auth = context(member_ids=(1,), group_ids=(10,))
    assert auth.can_update_member(10, 1)
    assert not auth.can_update_member(10, 2)


def test_leader_can_update_any_member_in_their_group():
    auth = context(member_ids=(1,), group_ids=(10,), leader_group_ids=(10,))
    assert auth.can_update_member(10, 2)
    assert not auth.can_update_member(11, 2)
