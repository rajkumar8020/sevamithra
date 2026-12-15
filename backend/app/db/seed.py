import logging

from sqlalchemy import select

from app.db.session import get_session_factory, init_db
from app.models.feedback import FeedbackRecord
from app.models.profile import CitizenProfile
from app.rag.ingest import ingest_schemes

logger = logging.getLogger(__name__)


def seed_demo_data() -> dict[str, int]:
    """Populate Chroma with SAMPLE schemes and seed a non-PII demo profile & feedback."""
    schemes_count = ingest_schemes()

    init_db()
    session_local = get_session_factory()
    db = session_local()
    seeded_profiles = 0
    seeded_feedback = 0

    try:
        existing_profile = (
            db.execute(
                select(CitizenProfile).where(CitizenProfile.session_id == "demo-farmer")
            )
            .scalars()
            .first()
        )
        if existing_profile is None:
            db.add(
                CitizenProfile(
                    session_id="demo-farmer",
                    occupation="farmer",
                    age=42,
                    gender="male",
                    social_category="bc",
                    income_band="1l_to_2_5l",
                    state="Telangana",
                    district="Warangal",
                    mandal="Hanamkonda",
                    crop_damaged=True,
                    consent_given=True,
                )
            )
            seeded_profiles = 1

        existing_fb = db.execute(select(FeedbackRecord)).scalars().first()
        if existing_fb is None:
            db.add(
                FeedbackRecord(
                    session_id="demo-farmer",
                    category="general",
                    scheme_id="sample-farmer-crop-loss-relief",
                    rating=5,
                    message="Demo seed feedback: clear SAMPLE scheme checklist.",
                    status="open",
                )
            )
            seeded_feedback = 1

        db.commit()
    finally:
        db.close()

    return {
        "schemes_ingested": schemes_count,
        "profiles_seeded": seeded_profiles,
        "feedback_seeded": seeded_feedback,
    }


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    summary = seed_demo_data()
    print(f"Seed complete: {summary}")
