from datetime import datetime

import pytest

from models.config import DaysThreshold, OverseerrConfig, RatingThreshold
from models.external_rating import ExternalRating
from models.movie_info import MovieInfo
from models.retention_decision import RetentionReason
from movie_cleaner import MovieCleaner
from services.config import _email_list


def _cleaner() -> MovieCleaner:
    cleaner = MovieCleaner.__new__(MovieCleaner)
    cleaner.config = type(
        "Config",
        (),
        {
            "overseerr": OverseerrConfig(
                url="",
                api_key="",
                email="",
                password="",
                admin_emails=["dan@x.com"],
                automated_emails=["picker@x.com"],
            ),
            "days_threshold": DaysThreshold(
                admin=365, user=14, low_rating=30, mid=90, automated=90
            ),
            "rating_threshold": RatingThreshold(admin=5, user=5, low_rating=3),
        },
    )()
    return cleaner


def _movie(requested_by: str | None) -> MovieInfo:
    return MovieInfo(
        title="A",
        tmdb_id=1,
        radarr_id=1,
        added_at=datetime(2026, 1, 1),
        external_ratings=ExternalRating(None, None, None, None, None),
        requested_by=requested_by,
        last_watched=None,
        user_rating=None,
        expires_at=None,
    )


@pytest.mark.parametrize(
    ("requested_by", "reason", "days"),
    [
        ("Picker@x.com", RetentionReason.UNRATED_AUTOMATED, 90),
        ("dan@x.com", RetentionReason.UNRATED_ADMIN, 365),
        (None, RetentionReason.UNRATED_ADMIN, 365),
        ("gabe@x.com", RetentionReason.UNRATED_USER, 14),
    ],
)
def test_unrated_window_follows_requester(requested_by, reason, days):
    cleaner = _cleaner()
    movie = _movie(requested_by)

    assert cleaner._retention_window(movie, cleaner._decision_inputs(movie)) == (
        reason,
        days,
    )


def test_email_list_matches_whole_addresses():
    emails = _email_list(" Dan@x.com, picker@x.com ,")

    assert emails == ["dan@x.com", "picker@x.com"]
    assert "n@x.com" not in emails
