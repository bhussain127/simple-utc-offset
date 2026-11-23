import re
from datetime import timedelta, timezone

# A UTC offset parser.
#
# We accept a deliberately small grammar:
#   optional prefix (UTC or GMT)
#   optional sign
#   hours (1-2 digits)
#   optional minutes, either glued to the hours ("0530") or after a colon
#   optional colon form with only minutes ("+05:30")
#
# The parser returns datetime.timezone instances so callers can use the result
# directly with datetime arithmetic.
#
# Why this shape?  The brief gives three examples: 'GMT-5', '+0530', 'UTC+02:00'.
# We treat the prefix as optional and case-insensitive, and we require that a
# sign be present unless the string is exactly "UTC" or "GMT" (meaning UTC).
# We do NOT accept bare "5" because that is ambiguous: is it +5 or -5?
# We do NOT accept names like "EST" because that is a timezone name, not an
# offset, and the mapping is political rather than arithmetic.

UTC_OFFSET_RE = re.compile(
    r"""
    ^
    (?P<prefix>UTC|GMT)?
    (?P<sign>[+-])?
    (?:(?P<hours>\d{1,2})(?::?(?P<minutes>\d{2}))?)?
    $
    """,
    re.VERBOSE | re.IGNORECASE,
)


def parse_utc_offset(text: str) -> timezone:
    """Parse a human-written UTC offset and return a ``datetime.timezone``.

    Accepted forms (case-insensitive, surrounding whitespace ignored):

    * ``UTC``, ``GMT`` -- zero offset
    * ``GMT-5``, ``UTC+2`` -- whole hours
    * ``+0530``, ``-0800`` -- hours and minutes, no separator
    * ``UTC+02:00``, ``GMT-05:30`` -- colon-separated minutes

    A sign is required whenever hours are present.  Bare ``5`` is rejected
    because it does not say which side of UTC it is on.

    Raises ``ValueError`` for anything else.
    """
    if not isinstance(text, str):
        raise TypeError("offset must be a string")

    candidate = text.strip()
    if not candidate:
        raise ValueError("empty offset string")

    match = UTC_OFFSET_RE.match(candidate)
    if match is None:
        raise ValueError(f"not a recognised UTC offset: {text!r}")

    prefix = match.group("prefix")
    sign = match.group("sign")
    hours_text = match.group("hours")
    minutes_text = match.group("minutes")

    # "UTC" or "GMT" on their own are the zero offset.  Any other string
    # without a sign is rejected, even though the regex technically allows
    # it, because the sign is what tells us the direction.
    if sign is None:
        if prefix is not None and hours_text is None:
            return timezone.utc
        raise ValueError(f"offset must include a sign: {text!r}")

    if hours_text is None:
        raise ValueError(f"offset must include hours: {text!r}")

    hours = int(hours_text)
    minutes = int(minutes_text) if minutes_text is not None else 0

    if hours > 23:
        raise ValueError(f"hours out of range (max 23): {text!r}")
    if minutes > 59:
        raise ValueError(f"minutes out of range (max 59): {text!r}")

    total = timedelta(hours=hours, minutes=minutes)
    if sign == "-":
        total = -total

    # datetime.timezone accepts offsets strictly between -24h and +24h.
    try:
        return timezone(total)
    except ValueError as exc:
        raise ValueError(f"offset out of range: {text!r}") from exc
