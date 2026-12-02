import json
from pathlib import Path
from django.conf import settings
from django.core.management.base import BaseCommand

DATA_FILE = Path(settings.BASE_DIR) / "data" / "exercises.json"


class Command(BaseCommand):
    help = "Szuka ćwiczenia w bazie danych i wyświetla je "

    def add_arguments(self, parser):
        parser.add_argument("query")

    def handle(self, *args, **options):
        query = options["query"].lower()
        exercises = json.loads(DATA_FILE.read_text())
        for ex in exercises:
            if query in ex["name"].lower():
                muscles = ", ".join(ex["primaryMuscles"])
                self.stdout.write(f"{ex['id']} | {muscles}")
