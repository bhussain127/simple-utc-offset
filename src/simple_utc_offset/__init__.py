"""Public API for simple_utc_offset.

Exports the parser and the exception type it raises.
"""

from .core import UTC_OFFSET_RE, parse_utc_offset

__all__ = ["parse_utc_offset", "UTC_OFFSET_RE"]
