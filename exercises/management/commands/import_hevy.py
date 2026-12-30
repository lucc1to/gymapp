import csv
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from exercises.hevy_map import HEVY_TO_APP
from exercises.models import Exercise
from training.models import SessionSet, WorkoutSession

DATE_FORMATS = ["%d %b %Y, %H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M"]


def parse_date(text):
    for fmt in DATE_FORMATS:
        try:
            return timezone.make_aware(datetime.strptime(text.strip(), fmt))
        except ValueError:
            continue
    raise CommandError(f"Nieznany format daty: {text!r}")


def to_decimal(text):
    if not text:
        return Decimal("0")
    return Decimal(text).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


class Command(BaseCommand):
    help = "Importuje treningi z eksportu CSV aplikacji Hevy"

    def add_arguments(self, parser):
        parser.add_argument("csv_path")
        parser.add_argument("--user", help="nazwa użytkownika, do którego trafią treningi")
        parser.add_argument("--list", action="store_true", help="tylko wypisz ćwiczenia z pliku")

    def handle(self, *args, **options):
        with open(options["csv_path"], encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        if not rows:
            raise CommandError("Plik jest pusty")
        if "weight_kg" not in rows[0]:
            raise CommandError("Brak kolumny weight_kg – w Hevy ustaw kilogramy i wyeksportuj ponownie")

        if options["list"]:
            self.list_exercises(rows)
            return
        if not options["user"]:
            raise CommandError("Podaj --user")

        user = get_user_model().objects.get(username=options["user"])
        exercises = {e.name: e for e in Exercise.objects.all()}

        workouts = defaultdict(list)
        for row in rows:
            workouts[(row["title"], row["start_time"], row["end_time"])].append(row)

        imported = skipped = 0
        missing = Counter()
        with transaction.atomic():
            for (title, start, end), sets in workouts.items():
                started_at = parse_date(start)
                if WorkoutSession.objects.filter(user=user, started_at=started_at).exists():
                    skipped += 1
                    continue
                session = WorkoutSession.objects.create(
                    user=user, name=title or "Trening z Hevy",
                    started_at=started_at, finished_at=parse_date(end),
                )
                self.add_sets(session, sets, exercises, missing)
                imported += 1

        self.stdout.write(self.style.SUCCESS(f"Zaimportowano treningów: {imported}, pominięto (już były): {skipped}"))
        if missing:
            self.stdout.write(self.style.WARNING("Pominięte ćwiczenia bez mapowania:"))
            for name, count in missing.most_common():
                self.stdout.write(f"  {count:4d}  {name}")

    def add_sets(self, session, sets, exercises, missing):
        order = {}
        numbers = Counter()
        for row in sets:
            hevy_name = row["exercise_title"]
            exercise = exercises.get(HEVY_TO_APP.get(hevy_name))
            if exercise is None:
                missing[hevy_name] += 1
                continue
            if row.get("set_type") == "warmup" or not row.get("reps"):
                continue
            order.setdefault(exercise.pk, len(order) + 1)
            numbers[exercise.pk] += 1
            rpe = row.get("rpe")
            SessionSet.objects.create(
                session=session,
                exercise=exercise,
                order=order[exercise.pk],
                set_number=numbers[exercise.pk],
                weight_kg=to_decimal(row.get("weight_kg")),
                reps=int(float(row["reps"])),
                rir=max(0, round(10 - float(rpe))) if rpe else None,
                done=True,
            )

    def list_exercises(self, rows):
        counts = Counter(r["exercise_title"] for r in rows)
        for name, count in counts.most_common():
            mark = "OK " if name in HEVY_TO_APP else "?? "
            self.stdout.write(f"{mark}{count:4d}  {name}")