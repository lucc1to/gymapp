from datetime import datetime, timedelta

from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase
from django.utils import timezone

from exercises.models import Exercise
from training.models import SessionSet, WorkoutSession

from .rules import BENCH, SetData, evaluate
from .services import sync

START = datetime(2026, 1, 5, 18, 0)


def bench(weight, reps=5):
    return SetData(BENCH, "chest", weight, reps)


class EvaluateTests(SimpleTestCase):
    def test_first_workout(self):
        unlocked, _ = evaluate([(START, [bench(50)])], 3)
        self.assertEqual(unlocked["workouts_1"], START)
        self.assertNotIn("workouts_10", unlocked)

    def test_tonnage_date_is_the_session_that_crossed_the_line(self):
        second = START + timedelta(days=2)
        sessions = [(START, [bench(60, 10)]), (second, [bench(60, 10)])]
        unlocked, _ = evaluate(sessions, 3)
        self.assertEqual(unlocked["tonnage_1"], second)

    def test_first_session_is_not_a_record(self):
        _, state = evaluate([(START, [bench(50)])], 3)
        self.assertEqual(state["prs"], 0)

    def test_record_counted_once_per_session(self):
        sessions = [(START, [bench(50)]), (START + timedelta(days=2), [bench(55), bench(60)])]
        _, state = evaluate(sessions, 3)
        self.assertEqual(state["prs"], 1)

    def test_high_reps_do_not_count_for_lifts(self):
        _, state = evaluate([(START, [bench(60, 30)])], 3)
        self.assertEqual(state["bench"], 0)

    def test_streak(self):
        sessions = [(START + timedelta(weeks=w), [bench(50)]) for w in (0, 1, 2, 3, 5)]
        unlocked, state = evaluate(sessions, 1)
        self.assertEqual(state["streak"], 4)
        self.assertIn("streak_4", unlocked)


class SyncTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("a", password="x")
        self.other = User.objects.create_user("b", password="x")
        exercise = Exercise.objects.create(name=BENCH)
        self.session = WorkoutSession.objects.create(user=self.user, name="Push", finished_at=timezone.now())
        SessionSet.objects.create(
            session=self.session, exercise=exercise, set_number=1, weight_kg=50, reps=5, done=True
        )

    def test_sync_reports_new_only_once(self):
        self.assertEqual([a.code for a in sync(self.user)[0]], ["workouts_1"])
        self.assertEqual(sync(self.user)[0], [])

    def test_users_are_isolated(self):
        sync(self.user)
        sync(self.other)
        self.assertFalse(self.other.achievements.exists())

    def test_deleted_workout_removes_achievement(self):
        sync(self.user)
        self.session.delete()
        sync(self.user)
        self.assertFalse(self.user.achievements.exists())