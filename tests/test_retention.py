import unittest
from datetime import datetime, timezone, timedelta
from genai.security.retention import expiration_time, is_expired


class RetentionTests(unittest.TestCase):
    def test_utc_expiration_and_boundary(self):
        created = datetime(2026, 1, 1, tzinfo=timezone(timedelta(hours=2)))
        expires = expiration_time(created, 30)
        self.assertEqual(expires, datetime(2026, 1, 30, 22, tzinfo=timezone.utc))
        self.assertFalse(is_expired(created, 30, expires - timedelta(microseconds=1)))
        self.assertTrue(is_expired(created, 30, expires))

    def test_naive_dates_and_unbounded_retention_rejected(self):
        with self.assertRaises(ValueError): expiration_time(datetime(2026, 1, 1), 30)
        with self.assertRaises(ValueError): expiration_time(datetime.now(timezone.utc), 0)
        with self.assertRaises(ValueError): is_expired(datetime.now(timezone.utc), 30, datetime.now())


if __name__ == '__main__': unittest.main()
