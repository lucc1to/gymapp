from datetime import date, timedelta

from django.test import SimpleTestCase

from .consistency import current_streak, heatmap, longest_streak, week_start


def mondays(start, n):
    return [start + timedelta(weeks=i) for i in range(n)]


class StreakTests(SimpleTestCase):
    today = date(2026, 12, 30)

    def test_week_start_is_monday(self):
        self.assertEqual(week_start(self.today).weekday(), 0)

    def test_three_full_weeks(self):
        monday = week_start(self.today) - timedelta(weeks=3)
        days = {m + timedelta(days=d) for m in mondays(monday, 3) for d in (0, 2, 4)}
        self.assertEqual(current_streak(days, 3, self.today), 3)

    def test_unfinished_current_week_does_not_break_streak(self):
        monday = week_start(self.today) - timedelta(weeks=2)
        days = {m + timedelta(days=d) for m in mondays(monday, 2) for d in (0, 2, 4)}
        days.add(week_start(self.today))
        self.assertEqual(current_streak(days, 3, self.today), 2)

    def test_gap_breaks_streak(self):
        monday = week_start(self.today) - timedelta(weeks=4)
        days = {monday, monday + timedelta(weeks=2), monday + timedelta(weeks=3)}
        self.assertEqual(current_streak(days, 1, self.today), 2)
        self.assertEqual(longest_streak(days, 1), 2)

    def test_empty(self):
        self.assertEqual(current_streak(set(), 3, self.today), 0)
        self.assertEqual(longest_streak(set(), 3), 0)

    def test_heatmap_marks_missed_planned_day(self):
        monday = week_start(self.today)
        cols = heatmap({monday}, {monday: 1000.0}, {0, 2}, self.today, weeks=1)
        states = [c["state"] for c in cols[0]]
        self.assertEqual(states[:4], ["done", "rest", "missed", "future"])

    def test_nothing_missed_before_first_workout(self):
        monday = week_start(self.today)
        first = monday + timedelta(days=1)
        cols = heatmap({first}, {first: 1000.0}, {0, 2}, self.today, weeks=1)
        states = [c["state"] for c in cols[0]]
        self.assertEqual(states[:3], ["rest", "done", "missed"])