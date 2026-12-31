from datetime import timedelta
from typing import NamedTuple
from training.consistency import week_start

BENCH = "Wyciskanie sztangi na ławce płaskiej"
SQUAT = "Przysiad ze sztangą"
DEADLIFT = "Martwy ciąg"

class SetData(NamedTuple):
    exercise: str
    region: str
    weight: float
    reps: int

class Achievement(NamedTuple):
    code: str
    icon: str
    title: str
    description: str
    metric: str
    goal: int


ACHIEVEMENTS = [
    Achievement("workouts_1", "👟", "Pierwszy krok", "Zrób pierwszy trening", "workouts", 1),
    Achievement("workouts_10", "💪", "Rozgrzany", "10 treningów", "workouts", 10),
    Achievement("workouts_50", "🏋️", "Stały bywalec", "50 treningów", "workouts", 50),
    Achievement("workouts_100", "💯", "Setka", "100 treningów", "workouts", 100),
    Achievement("workouts_250", "🗿", "Mebel na siłowni", "250 treningów", "workouts", 250),
    Achievement("tonnage_1", "🚗", "Maluch", "Przerzuć łącznie 1 t", "tonnage", 1),
    Achievement("tonnage_10", "🚌", "Autobus", "Przerzuć łącznie 10 t", "tonnage", 10),
    Achievement("tonnage_100", "🐋", "Płetwal", "Przerzuć łącznie 100 t", "tonnage", 100),
    Achievement("tonnage_1000", "🚢", "Statek", "Przerzuć łącznie 1000 t", "tonnage", 1000),
    Achievement("streak_4", "🔥", "Miesiąc ognia", "4 tygodnie z rzędu z celem", "streak", 4),
    Achievement("streak_12", "🌋", "Kwartał", "12 tygodni z rzędu z celem", "streak", 12),
    Achievement("streak_26", "⚡", "Pół roku", "26 tygodni z rzędu z celem", "streak", 26),
    Achievement("streak_52", "👑", "Rok bez wymówek", "52 tygodnie z rzędu z celem", "streak", 52),
    Achievement("prs_1", "⭐", "Nowy rekord", "Pobij pierwszy rekord", "prs", 1),
    Achievement("prs_10", "🌟", "Seryjny rekordzista", "Pobij 10 rekordów", "prs", 10),
    Achievement("prs_50", "🏆", "Łamacz rekordów", "Pobij 50 rekordów", "prs", 50),
    Achievement("bench_60", "🥉", "Ławka 60", "Szacowany 1RM 60 kg na ławce", "bench", 60),
    Achievement("bench_100", "🥇", "Klub 100", "Szacowany 1RM 100 kg na ławce", "bench", 100),
    Achievement("squat_100", "🦵", "Przysiad 100", "Szacowany 1RM 100 kg w przysiadzie", "squat", 100),
    Achievement("squat_140", "🦍", "Przysiad 140", "Szacowany 1RM 140 kg w przysiadzie", "squat", 140),
    Achievement("deadlift_140", "🪨", "Ciąg 140", "Szacowany 1RM 140 kg w martwym ciągu", "deadlift", 140),
    Achievement("deadlift_180", "🏗️", "Dźwig", "Szacowany 1RM 180 kg w martwym ciągu", "deadlift", 180),
    Achievement("early_10", "🌅", "Ranny ptaszek", "10 treningów zaczętych przed 8:00", "early", 10),
    Achievement("regions_7", "🧩", "Komplet", "Wszystkie partie w jednym tygodniu", "regions", 7),
]

LIFTS = {BENCH: "bench", SQUAT: "squat", DEADLIFT: "deadlift"}

def e1rm(weight, reps):
    if reps<=1:
        return weight
    return weight * (1 + reps / 30)

def evaluate(sessions, weekly_target):
    state = {a.metric: 0 for a in ACHIEVEMENTS}
    unlocked = {}
    best = {}
    days = {}
    regions = {}
    runs = {}

    for started, sets in sessions:
        week = week_start(started.date())
        state["workouts"] += 1
        state["tonnage"] += sum(s.weight * s.reps for s in sets) / 1000
        if started.hour < 8:
            state["early"] += 1
        days.setdefault(week, set()).add(started.date())
        if len(days[week]) >= weekly_target:
            runs[week] = runs.get(week - timedelta(weeks=1), 0) + 1
            state["streak"] = max(state["streak"], runs[week])
        regions.setdefault(week, set()).update(s.region for s in sets if s.region)
        state["regions"] = max(state["regions"], len(regions[week]))
        session_best={}
        for s in sets:
            if 1<=s.reps<=12:
                session_best[s.exercise] = max(session_best.get(s.exercise, 0), e1rm(s.weight, s.reps))
        for exercise, value in session_best.items():
            if exercise in best and value > best[exercise]:
                state["prs"] += 1
            best[exercise] = max(best.get(exercise, 0), value)
            if exercise in LIFTS:
                metric = LIFTS[exercise]
                state[metric] = max(state[metric], value)
        for a in ACHIEVEMENTS:
            if a.code not in unlocked and state[a.metric] >= a.goal:
                unlocked[a.code] = started
    return unlocked, state