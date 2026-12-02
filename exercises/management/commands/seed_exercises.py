from django.core.management.base import BaseCommand

from exercises.models import Exercise

M = Exercise.Muscle
EXERCISES = [
    # Klatka
    ("Wyciskanie sztangi na ławce płaskiej", M.CHEST),
    ("Wyciskanie sztangi na ławce skośnej", M.CHEST),
    ("Wyciskanie hantli na ławce płaskiej", M.CHEST),
    ("Wyciskanie hantli na ławce skośnej", M.CHEST),
    ("Rozpiętki z hantlami", M.CHEST),
    ("Rozpiętki na bramie", M.CHEST),
    ("Butterfly (maszyna)", M.CHEST),
    ("Wyciskanie na maszynie", M.CHEST),
    ("Pompki", M.CHEST),
    ("Pompki na poręczach (dipy)", M.CHEST),
    # Plecy
    ("Martwy ciąg", M.BACK),
    ("Podciąganie nachwytem", M.BACK),
    ("Podciąganie podchwytem", M.BACK),
    ("Ściąganie drążka wyciągu górnego", M.BACK),
    ("Wiosłowanie sztangą w opadzie", M.BACK),
    ("Wiosłowanie hantlem jednorącz", M.BACK),
    ("Wiosłowanie na wyciągu dolnym", M.BACK),
    ("Wiosłowanie na maszynie", M.BACK),
    ("Pullover na wyciągu", M.BACK),
    ("Szrugsy z hantlami", M.BACK),
    # Barki
    ("Wyciskanie żołnierskie (OHP)", M.SHOULDERS),
    ("Wyciskanie hantli nad głowę siedząc", M.SHOULDERS),
    ("Wznosy hantli bokiem", M.SHOULDERS),
    ("Wznosy bokiem na wyciągu", M.SHOULDERS),
    ("Odwrotne rozpiętki", M.SHOULDERS),
    ("Face pull", M.SHOULDERS),
    ("Arnoldki", M.SHOULDERS),
    # Biceps
    ("Uginanie ramion ze sztangą", M.BICEPS),
    ("Uginanie ramion z hantlami", M.BICEPS),
    ("Uginanie młotkowe", M.BICEPS),
    ("Uginanie na modlitewniku", M.BICEPS),
    ("Uginanie ramion na wyciągu", M.BICEPS),
    # Triceps
    ("Prostowanie ramion na wyciągu", M.TRICEPS),
    ("Wyciskanie francuskie", M.TRICEPS),
    ("Wyciskanie sztangi wąsko", M.TRICEPS),
    ("Prostowanie ramienia nad głową z hantlem", M.TRICEPS),
    ("Pompki w podporze tyłem", M.TRICEPS),
    # Nogi
    ("Przysiad ze sztangą", M.LEGS),
    ("Przysiad bułgarski", M.LEGS),
    ("Wypychanie na suwnicy", M.LEGS),
    ("Hack przysiad", M.LEGS),
    ("Martwy ciąg rumuński", M.LEGS),
    ("Wyprosty nóg na maszynie", M.LEGS),
    ("Uginanie nóg na maszynie", M.LEGS),
    ("Wykroki z hantlami", M.LEGS),
    ("Hip thrust", M.LEGS),
    ("Wspięcia na palce", M.LEGS),
    # Brzuch
    ("Plank", M.ABS),
    ("Brzuszki", M.ABS),
    ("Unoszenie nóg w zwisie", M.ABS),
    ("Allahy (spięcia na wyciągu)", M.ABS),
    ("Russian twist", M.ABS),
]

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


class Command(BaseCommand):
    help = "Dodaje do bazy popularne ćwiczenia"

    def handle(self, *args, **options):
        added = 0
        for name, muscle in EXERCISES:
            _, created = Exercise.objects.get_or_create(
                name=name,
                defaults={"muscle": muscle},
            )
            if created:
                added += 1
        total = Exercise.objects.count()
        self.stdout.write(
            self.style.SUCCESS(
                f"Dodano {added} nowych ćwiczeń. W bazie jest teraz {total} ćwiczeń."
            )
        )
