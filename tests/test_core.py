import unittest
from datetime import timedelta, timezone

from simple_utc_offset import parse_utc_offset


class ParseUTCOffsetTests(unittest.TestCase):
    def test_utc_prefix_alone_is_zero(self):
        self.assertEqual(parse_utc_offset("UTC"), timezone.utc)
        self.assertEqual(parse_utc_offset("GMT"), timezone.utc)

    def test_lowercase_prefix_and_whitespace(self):
        self.assertEqual(parse_utc_offset("  utc+2  "), timezone(timedelta(hours=2)))
        self.assertEqual(parse_utc_offset("\tgmt-5\n"), timezone(timedelta(hours=-5)))

    def test_whole_hour_signs(self):
        self.assertEqual(parse_utc_offset("GMT-5"), timezone(timedelta(hours=-5)))
        self.assertEqual(parse_utc_offset("UTC+2"), timezone(timedelta(hours=2)))
        self.assertEqual(parse_utc_offset("+0"), timezone.utc)

    def test_compact_hours_and_minutes(self):
        self.assertEqual(parse_utc_offset("+0530"), timezone(timedelta(hours=5, minutes=30)))
        self.assertEqual(parse_utc_offset("-0800"), timezone(timedelta(hours=-8)))
        self.assertEqual(parse_utc_offset("UTC+0230"), timezone(timedelta(hours=2, minutes=30)))

    def test_colon_separated_minutes(self):
        self.assertEqual(parse_utc_offset("UTC+02:00"), timezone(timedelta(hours=2)))
        self.assertEqual(parse_utc_offset("GMT-05:30"), timezone(timedelta(hours=-5, minutes=-30)))
        self.assertEqual(parse_utc_offset("+00:45"), timezone(timedelta(minutes=45)))

    def test_no_prefix_no_colon(self):
        self.assertEqual(parse_utc_offset("-1130"), timezone(timedelta(hours=-11, minutes=-30)))
        self.assertEqual(parse_utc_offset("+14"), timezone(timedelta(hours=14)))

    def test_result_is_usable_with_datetime(self):
        from datetime import datetime

        tz = parse_utc_offset("+0530")
        dt = datetime(2024, 1, 1, 12, 0, tzinfo=tz)
        self.assertEqual(dt.utcoffset(), timedelta(hours=5, minutes=30))

    def test_rejects_empty_and_non_string(self):
        with self.assertRaises(ValueError):
            parse_utc_offset("")
        with self.assertRaises(ValueError):
            parse_utc_offset("   ")
        with self.assertRaises(TypeError):
            parse_utc_offset(None)  # type: ignore[arg-type]

    def test_rejects_missing_sign(self):
        with self.assertRaises(ValueError):
            parse_utc_offset("5")
        with self.assertRaises(ValueError):
            parse_utc_offset("12:00")

    def test_rejects_out_of_range_components(self):
        with self.assertRaises(ValueError):
            parse_utc_offset("+24:00")
        with self.assertRaises(ValueError):
            parse_utc_offset("+0060")
        with self.assertRaises(ValueError):
            parse_utc_offset("UTC+99")

    def test_rejects_garbage(self):
        for bad in ("EST", "+5x", "UTC+", "--5", "+05:0", "+05:000", "UTC+02:00:00"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    parse_utc_offset(bad)

    def test_extreme_but_valid_offsets(self):
        self.assertEqual(parse_utc_offset("+14:00"), timezone(timedelta(hours=14)))
        self.assertEqual(parse_utc_offset("-12:00"), timezone(timedelta(hours=-12)))


if __name__ == "__main__":
    unittest.main()
