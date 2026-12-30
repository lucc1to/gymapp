from datetime import date
from django.test import SimpleTestCase
from .analytics import moving_average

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