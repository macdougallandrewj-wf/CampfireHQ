from datetime import date, timedelta

from .database import Base, SessionLocal, engine
from .models import Chapter, ChapterStatus, Group, Member, RSVP, RSVPStatus, Signal
from .invite_auth import create_invite

Base.metadata.create_all(bind=engine)


def seed():
    db = SessionLocal()
    try:
        if db.query(Group).count():
            from datetime import datetime
            from .models import Invite

            leader = (
                db.query(Member)
                .filter(Member.role == "Leader")
                .order_by(Member.id)
                .first()
            )
            if not leader:
                raise RuntimeError("Database exists, but no leader roster member was found.")

            unused_invites = (
                db.query(Invite)
                .filter(
                    Invite.member_id == leader.id,
                    Invite.used_at.is_(None),
                    Invite.revoked_at.is_(None),
                )
                .all()
            )
            for invite in unused_invites:
                invite.revoked_at = datetime.utcnow()

            leader_invite = create_invite(db, leader, expires_days=30)
            db.commit()
            print("Database already seeded", flush=True)
            print(f"LEADER_INVITE_TOKEN={leader_invite}", flush=True)
            return

        group = Group(name="Scarlett Year 3", year_label="Year 3", location="Wake Forest, NC")
        db.add(group)
        db.flush()

        rows = [
            ("Andrew MacDougall", "Rolling Thunder", "Scarlett", "Blooming Flower", "macdougall.andrewj@gmail.com", "Leader"),
            ("Dan Hennen", "Hungry Bear", "Mia", "Playful Cub", "danhenn2@gmail.com", None),
            ("Mike Shanahan", "Blazing Dragon", "Aubrielle", "Racing Tiger", "mpaulshanahan@gmail.com", "Treasure Keeper"),
            ("Jake Britt", "Big Cat", "Haddie", "Sparkling Kitty", "jakebritt94@gmail.com", None),
            ("Steve Avent", None, "Emily", "Starlight", "steve.avent@gmail.com", None),
            ("Patrick Dellapace", "Surf Ninja", "Cali", None, "Patrick.dellapace@gmail.com", None),
            ("Derek Payne", "Howling River", "Azalea", "Friendly Wolf", "derek.d.payne@gmail.com", None),
        ]
        members = []
        for dad, dad_name, daughter, daughter_name, email, role in rows:
            member = Member(
                group_id=group.id,
                dad_name=dad,
                dad_guide_name=dad_name,
                daughter_name=daughter,
                daughter_guide_name=daughter_name,
                email=email,
                role=role,
            )
            db.add(member)
            members.append(member)
        db.flush()

        leader_invite = create_invite(db, members[0], expires_days=30)
        print(f"LEADER_INVITE_TOKEN={leader_invite}", flush=True)

        kickoff = Chapter(
            group_id=group.id,
            title="2026–2027 Y Guides Kickoff",
            description=(
                "Reconnect after the summer, let the girls play, review the Y Guides year, "
                "and choose a few simple adventures and traditions together."
            ),
            source="group",
            status=ChapterStatus.GAUGING_INTEREST,
            event_date=date.today() + timedelta(days=21),
            start_time="6:00 PM",
            location="Wake Forest area — final location to be selected",
            packing_list="Ideas for the year, calendar conflicts, water, and something simple for the girls to play with",
            agenda=(
                "Reconnect; girls play; review Fall and Spring outings, Drive-In Movie Night, "
                "and monthly meetup rhythm; gather standing availability; choose 2–3 traditions; "
                "select the next low-key activity."
            ),
        )
        db.add(kickoff)
        db.flush()

        for member in members:
            db.add(RSVP(chapter_id=kickoff.id, member_id=member.id, status=RSVPStatus.NO_RESPONSE))

        signals = [
            ("group_created", "Scarlett Year 3 joined Campfire."),
            ("newsletter_received", "Campfire summarized the August Y Guides newsletter."),
            ("fees_open", "Second- and Third-Year yearly fees open August 3."),
            ("captains_meeting", "Second- and Third-Year Captains Meeting: September 8, 5:30–6:30 PM at McKimmon Conference Center."),
            ("chapter_created", "Campfire created “2026–2027 Y Guides Kickoff” and is ready to gauge interest."),
        ]
        for kind, message in signals:
            db.add(Signal(group_id=group.id, kind=kind, message=message))

        savannah = Group(name="Savannah Year 1", year_label="Year 1", location="Wake Forest, NC")
        db.add(savannah)
        db.flush()
        db.add(
            Member(
                group_id=savannah.id,
                dad_name="Andrew MacDougall",
                dad_guide_name="Rolling Thunder",
                daughter_name="Savannah",
                email="macdougall.andrewj@gmail.com",
                role="Leader",
            )
        )
        db.add(Signal(group_id=savannah.id, kind="group_created", message="Savannah Year 1 joined Campfire. Crew formation is next."))
        db.add(Signal(group_id=savannah.id, kind="registration_open", message="First-Year crew registration forms open August 3."))
        db.add(Signal(group_id=savannah.id, kind="first_year_meetings", message="First-Year Dads meetings are scheduled for September 8, 9, and 16."))

        db.commit()
        print("Seeded Campfire hosted pilot")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
