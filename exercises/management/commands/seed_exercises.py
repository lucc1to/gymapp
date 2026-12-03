import json
import urllib.request
from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand

from exercises.models import Exercise, MuscleGroup

DATA_FILE = Path(settings.BASE_DIR) / "data" / "exercises.json"
IMAGE_URL = "https://raw.githubusercontent.com/yuhonas/free-exercise-db/main/exercises/"

MUSCLES = {
    "chest": ("Klatka piersiowa", "chest"),
    "lats": ("Najszersze grzbietu", "back"),
    "middle back": ("Środek pleców", "back"),
    "lower back": ("Dolny odcinek pleców", "back"),
    "traps": ("Kaptury", "back"),
    "neck": ("Szyja", "back"),
    "shoulders": ("Barki", "shoulders"),
    "biceps": ("Biceps", "biceps"),
    "forearms": ("Przedramiona", "biceps"),
    "triceps": ("Triceps", "triceps"),
    "quadriceps": ("Czworogłowe uda", "legs"),
    "hamstrings": ("Dwugłowe uda", "legs"),
    "glutes": ("Pośladki", "legs"),
    "calves": ("Łydki", "legs"),
    "adductors": ("Przywodziciele", "legs"),
    "abductors": ("Odwodziciele", "legs"),
    "abdominals": ("Brzuch", "abs"),
}

SOURCE_IDS = {
    # Klatka
    "Wyciskanie sztangi na ławce płaskiej": "Barbell_Bench_Press_-_Medium_Grip",
    "Wyciskanie sztangi na ławce skośnej": "Barbell_Incline_Bench_Press_-_Medium_Grip",
    "Wyciskanie hantli na ławce płaskiej": "Dumbbell_Bench_Press",
    "Wyciskanie hantli na ławce skośnej": "Incline_Dumbbell_Press",
    "Rozpiętki z hantlami": "Dumbbell_Flyes",
    "Rozpiętki na bramie": "Cable_Crossover",
    "Butterfly (maszyna)": "Butterfly",
    "Wyciskanie na maszynie": "Machine_Bench_Press",
    "Pompki": "Pushups",
    "Pompki na poręczach (dipy)": "Dips_-_Chest_Version",
    # Plecy
    "Martwy ciąg": "Barbell_Deadlift",
    "Podciąganie nachwytem": "Pullups",
    "Podciąganie podchwytem": "Chin-Up",
    "Ściąganie drążka wyciągu górnego": "Wide-Grip_Lat_Pulldown",
    "Wiosłowanie sztangą w opadzie": "Bent_Over_Barbell_Row",
    "Wiosłowanie hantlem jednorącz": "One-Arm_Dumbbell_Row",
    "Wiosłowanie na wyciągu dolnym": "Seated_Cable_Rows",
    "Wiosłowanie na maszynie": "Leverage_Iso_Row",
    "Pullover na wyciągu": "Straight-Arm_Pulldown",
    "Szrugsy z hantlami": "Dumbbell_Shrug",
    # Barki
    "Wyciskanie żołnierskie (OHP)": "Standing_Military_Press",
    "Wyciskanie hantli nad głowę siedząc": "Dumbbell_Shoulder_Press",
    "Wznosy hantli bokiem": "Side_Lateral_Raise",
    "Wznosy bokiem na wyciągu": "Standing_Low-Pulley_Deltoid_Raise",
    "Odwrotne rozpiętki": "Reverse_Flyes",
    "Face pull": "Face_Pull",
    "Arnoldki": "Arnold_Dumbbell_Press",
    # Biceps
    "Uginanie ramion ze sztangą": "Barbell_Curl",
    "Uginanie ramion z hantlami": "Dumbbell_Bicep_Curl",
    "Uginanie młotkowe": "Hammer_Curls",
    "Uginanie na modlitewniku": "Preacher_Curl",
    "Uginanie ramion na wyciągu": "Standing_Biceps_Cable_Curl",
    # Triceps
    "Prostowanie ramion na wyciągu": "Triceps_Pushdown",
    "Wyciskanie francuskie": "EZ-Bar_Skullcrusher",
    "Wyciskanie sztangi wąsko": "Close-Grip_Barbell_Bench_Press",
    "Prostowanie ramienia nad głową z hantlem": "Standing_One-Arm_Dumbbell_Triceps_Extension",
    "Pompki w podporze tyłem": "Bench_Dips",
    # Nogi
    "Przysiad ze sztangą": "Barbell_Squat",
    "Przysiad bułgarski": "Split_Squat_with_Dumbbells",
    "Wypychanie na suwnicy": "Leg_Press",
    "Hack przysiad": "Hack_Squat",
    "Martwy ciąg rumuński": "Romanian_Deadlift",
    "Wyprosty nóg na maszynie": "Leg_Extensions",
    "Uginanie nóg na maszynie": "Lying_Leg_Curls",
    "Wykroki z hantlami": "Dumbbell_Lunges",
    "Hip thrust": "Barbell_Hip_Thrust",
    "Wspięcia na palce": "Standing_Calf_Raises",
    # Brzuch
    "Plank": "Plank",
    "Brzuszki": "Crunches",
    "Unoszenie nóg w zwisie": "Hanging_Leg_Raise",
    "Allahy (spięcia na wyciągu)": "Cable_Crunch",
    "Russian twist": "Russian_Twist",
}


def muscle_slug(name):
    return name.replace(" ", "-")


class Command(BaseCommand):
    help = "Wypełniam baze cwiczeń: miesnie, instrukcje oraz zdjęcia"

    def handle(self, *args, **options):
        self.create_muscles()
        data = {ex["id"]: ex for ex in json.loads(DATA_FILE.read_text())}
        for name, source_id in SOURCE_IDS.items():
            exercise, _ = Exercise.objects.get_or_create(name=name)
            source = data.get(source_id)
            if source is None:
                self.stdout.write(
                    self.style.WARNING(f"Brak w bazie: {name} ({source_id})")
                )
                continue
            self.fill_exercise(exercise, source)
            self.stdout.write(f"OK: {name}")
        self.stdout.write(
            self.style.SUCCESS(f"Gotowe. Ćwiczeń w bazie: {Exercise.objects.count()}")
        )

    def create_muscles(self):
        for name, (pl_name, region) in MUSCLES.items():
            MuscleGroup.objects.update_or_create(
                slug=muscle_slug(name),
                defaults={"name": pl_name, "region": region},
            )

    def fill_exercise(self, exercise, source):
        primary = source["primaryMuscles"][0]
        exercise.primary_muscle = MuscleGroup.objects.get(slug=muscle_slug(primary))
        exercise.instructions = "\n".join(source["instructions"])
        exercise.source_id = source["id"]

        images = source.get("images", [])
        if len(images) >= 2 and not exercise.image_start:
            exercise.image_start.save(
                f"{source['id']}_0.jpg",
                ContentFile(self.download(images[0])),
                save=False,
            )
            exercise.image_end.save(
                f"{source['id']}_1.jpg",
                ContentFile(self.download(images[1])),
                save=False,
            )
        exercise.save()
        secondary = [muscle_slug(m) for m in source["secondaryMuscles"] if m != primary]
        exercise.secondary_muscles.set(MuscleGroup.objects.filter(slug__in=secondary))

    def download(self, path):
        with urllib.request.urlopen(IMAGE_URL + path, timeout=15) as response:
            return response.read()
