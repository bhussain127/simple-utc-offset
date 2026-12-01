# simple-utc-offset

Parses human-written UTC offsets such as `GMT-5`, `+0530`, and `UTC+02:00` into `datetime.timezone` objects.

```python
from datetime import datetime
from simple_utc_offset import parse_utc_offset

tz = parse_utc_offset("UTC+02:00")
dt = datetime(2024, 6, 1, 12, 0, tzinfo=tz)
print(dt.utcoffset())  # 2:00:00
```

## Why this exists

Datetime libraries need a `tzinfo` object, but configuration files and log lines usually carry a string like `GMT-5` or `+0530`. Writing a correct regex for that by hand is fiddly: the minutes are optional, the colon is optional, the prefix is optional, and the sign is mandatory in every case that has hours. This library encodes one clear grammar and rejects everything else.

The trade-off is strictness. We do not accept timezone abbreviations such as `EST` or `PST`, because those are names whose meaning depends on jurisdiction and season, not fixed offsets. We also do not accept a bare number like `5`, because it does not say which side of UTC it is on. If you have one of those, resolve it before calling this library.

## The awkward edge

`UTC` and `GMT` on their own mean zero offset and are accepted. `UTC+0` and `GMT-0` are also accepted. But a sign is required as soon as hours are present, so `5`, `12:00`, and `UTC5` are all rejected. This is deliberate: the sign is the only thing that distinguishes `+5` from `-5`.

## API

`parse_utc_offset(text: str) -> datetime.timezone`

Accepts, case-insensitively and ignoring surrounding whitespace:

- `UTC`, `GMT`
- `GMT-5`, `UTC+2`, `+0`, `-12`
- `+0530`, `-0800`, `UTC+0230`
- `UTC+02:00`, `GMT-05:30`, `+00:45`

Raises `ValueError` for anything else, including out-of-range hours (over 23) or minutes (over 59). Raises `TypeError` if the argument is not a string.

The module also exports the compiled pattern as `UTC_OFFSET_RE` for callers who want to validate a string before parsing it.

## Design notes

The window stores values eagerly rather than keeping running aggregates. Running
sums drift with floating point over long streams, and recomputing from a small
buffer is cheap enough that the drift is not worth the speed.

