# GymApp

Web app for planning and logging gym workouts – built from scratch with Django.
**Live demo:** https://gymapp-two-iota.vercel.app
![Workout session](docs/session.png)

## Features
- Create workout plans (exercises, sets, reps, weight, rest, RIR)
- Live workout session with timer – log actual weight/reps per set
- "Last time" hint for every set to track progressive overload
- Workout history with duration and total volume
- User accounts – each user sees only their own data

## Run locally
```bash
git clone https://github.com/lucc1to/gymapp.git
cd gymapp
./setup.sh
```

## Screenshots
| Workouts | Session | History |
|---|---|---|
| ![](docs/list.png) | ![](docs/session.png) | ![](docs/history.png) |