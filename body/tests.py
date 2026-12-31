from datetime import date
from django.test import SimpleTestCase
from .analytics import moving_average, weekly_rate

class MovingAverageTests(SimpleTestCase):
    def test_constant_values(self):
        points = [(date(2026, 1, d), 70.0) for d in range(1, 11)]
        self.assertTrue(all(avg == 70.0 for _, avg in moving_average(points)))

    def test_average_of_window(self):
        points = [(date(2026, 1, 1), 70.0), (date(2026, 1, 2), 72.0)]
        self.assertEqual(moving_average(points)[-1][1], 71.0)

    def test_window_drops_old_days(self):
        points = [(date(2026, 1, 1), 100.0), (date(2026, 1, 9), 70.0)]
        self.assertEqual(moving_average(points)[-1][1], 70.0)

class WeeklyRateTests(SimpleTestCase):
    def test_less_than_a_week_returns_none(self):
        self.assertIsNone(weekly_rate([]))
        self.assertIsNone(weekly_rate([(date(2026, 1, 1), 70.0), (date(2026, 1, 7), 69.0)]))

    def test_exactly_one_week(self):
        trend = [(date(2026, 1, 1), 70.0), (date(2026, 1, 8), 69.5)]
        self.assertAlmostEqual(weekly_rate(trend), -0.5)

    def test_long_gap_is_scaled_to_one_week(self):
        trend = [(date(2026, 1, 1), 70.0), (date(2026, 1, 22), 68.5)]
        self.assertAlmostEqual(weekly_rate(trend), -0.5)