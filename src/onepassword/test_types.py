from datetime import datetime

import pytest

from onepassword.types import parse_rfc3339


# Timestamps returned by environments.create and edit. Their precision depends on the
# clock that stamped them.
@pytest.mark.parametrize(
    "value, expected",
    [
        # Service account on Linux: nanoseconds.
        (
            "2026-12-01T16:15:12.312063177Z",
            datetime(2026, 12, 1, 16, 15, 12, 312063),
        ),
        # Desktop app 8.12.46: nanoseconds with a trailing zero trimmed.
        (
            "2026-11-20T22:10:54.98543968Z",
            datetime(2026, 11, 20, 22, 10, 54, 985439),
        ),
        # Windows' 100 ns clock.
        (
            "2026-11-20T23:35:19.0753278Z",
            datetime(2026, 11, 20, 23, 35, 19, 75327),
        ),
    ],
)
def test_parse_rfc3339_truncates_to_microseconds(value, expected):
    assert parse_rfc3339(value) == expected


@pytest.mark.parametrize(
    "value, expected",
    [
        ("2026-11-20T23:35:19Z", datetime(2026, 11, 20, 23, 35, 19)),
        ("2026-11-20T23:35:19.0Z", datetime(2026, 11, 20, 23, 35, 19)),
        ("2026-11-20T23:35:19.07Z", datetime(2026, 11, 20, 23, 35, 19, 70000)),
        ("2026-11-20T23:35:19.075Z", datetime(2026, 11, 20, 23, 35, 19, 75000)),
        ("2026-11-20T23:35:19.0753Z", datetime(2026, 11, 20, 23, 35, 19, 75300)),
        ("2026-11-20T23:35:19.07532Z", datetime(2026, 11, 20, 23, 35, 19, 75320)),
        ("2026-11-20T23:35:19.075327Z", datetime(2026, 11, 20, 23, 35, 19, 75327)),
    ],
)
def test_parse_rfc3339_up_to_six_digits(value, expected):
    assert parse_rfc3339(value) == expected


def test_parse_rfc3339_error_quotes_input():
    value = "2026-13-20T22:12:03.791765794Z"
    with pytest.raises(ValueError, match=f"Invalid RFC 3339 date format: {value}"):
        parse_rfc3339(value)
