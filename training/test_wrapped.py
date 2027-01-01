from datetime import date, datetime

from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from django.utils import timezone

from exercises.models import Exercise

from .models import SessionSet, WorkoutSession
from .wrapped import SessionData, SetData, period_bounds, previous_bounds, summarize

TODAY = date(2026, 12, 31)


def session(month, day, weight, reps=5, hours=1.0):
    return SessionData(datetime(2026, month, day, 18, 0), hours, [SetData("Ławka", (), weight, reps)])


def tile(summary, label):
    return next(t for t in summary["tiles"] if t["label"] == label)


class PeriodTests(SimpleTestCase):
    def test_december_ends_on_31(self):
        self.assertEqual(period_bounds(2026, 12), (date(2026, 12, 1), date(2026, 12, 31)))

    def test_running_month_compares_the_same_number_of_days(self):
        self.assertEqual(previous_bounds(2026, 3, date(2026, 3, 5)), (date(2026, 2, 1), date(2026, 2, 5)))

    def test_finished_month_compares_the_whole_previous_one(self):
        self.assertEqual(previous_bounds(2026, 1, TODAY), (date(2025, 12, 1), date(2025, 12, 31)))


class SummaryTests(SimpleTestCase):
    sessions = [session(1, 10, 60), session(2, 10, 70), session(2, 20, 80)]

    def test_only_sessions_from_the_period(self):
        s = summarize(self.sessions, 2026, 2, 1, 75, TODAY)
        self.assertEqual(s["workouts"], 2)
        self.assertEqual(tile(s, "treningów")["delta"], 100)

    def test_records_show_the_way_from_old_to_new(self):
        s = summarize(self.sessions, 2026, 2, 1, 75, TODAY)
        self.assertEqual(s["pr_count"], 2)
        self.assertAlmostEqual(s["records"][0]["old"], 70)
        self.assertAlmostEqual(s["records"][0]["new"], 80 * (1 + 5 / 30))

    def test_calories_use_weight_and_time(self):
        s = summarize(self.sessions, 2026, 2, 1, 75, TODAY)
        self.assertEqual(s["kcal"], (520, 900))
        self.assertIsNone(summarize(self.sessions, 2026, 2, 1, None, TODAY)["kcal"])

    def test_empty_period(self):
        s = summarize([], 2026, None, 3, 75, TODAY)
        self.assertEqual(s["workouts"], 0)
        self.assertIsNone(s["weekday"])


class WrappedViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("a", password="x")
        exercise = Exercise.objects.create(name="Ławka")
        workout = WorkoutSession.objects.create(user=self.user, name="Push", finished_at=timezone.now())
        SessionSet.objects.create(session=workout, exercise=exercise, set_number=1, weight_kg=50, reps=5, done=True)

    def test_owner_sees_the_workout(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("wrapped"))
        self.assertEqual(response.context["summary"]["workouts"], 1)

    def test_other_user_sees_nothing(self):
        self.client.force_login(User.objects.create_user("b", password="x"))
        response = self.client.get(reverse("wrapped"))
        self.assertEqual(response.context["summary"]["workouts"], 0)

    def test_wrong_month_is_404(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get("/wrapped/2026/13/").status_code, 404)