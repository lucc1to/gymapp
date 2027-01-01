from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST
from django.urls import reverse
from django.utils import timezone
from .forms import WorkoutForm, WorkoutExerciseForm, SessionSetForm
from .models import Workout, WorkoutExercise, WorkoutSession, SessionSet
from accounts.models import Profile
from exercises.models import Exercise
from .stats import exercise_progress, personal_records, sets_per_muscle, weekly_volume
from . import consistency as cons
from django.contrib import messages
from achievements.services import sync
from django.http import Http404
from achievements.rules import ACHIEVEMENTS
from . import wrapped as wr

@login_required
def workout_list(request):
    workouts = Workout.objects.filter(user=request.user)
    active = WorkoutSession.objects.filter(
        user=request.user, finished_at__isnull=True
    ).first()
    return render(
        request, "training/workout_list.html", {"workouts": workouts, "active": active}
    )


@login_required
def workout_detail(request, pk):
    workout = get_object_or_404(Workout, pk=pk, user=request.user)
    if request.method == "POST":
        form = WorkoutExerciseForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.workout = workout
            item.order = workout.items.count() + 1
            item.save()
            return redirect("workout_detail", pk=workout.pk)
    else:
        profile, created = Profile.objects.get_or_create(user=request.user)
        form = WorkoutExerciseForm(
            initial={"rest_seconds": profile.default_rest_seconds}
        )

    return render(
        request, "training/workout_detail.html", {"workout": workout, "form": form}
    )


@login_required
def workout_create(request):
    if request.method == "POST":
        form = WorkoutForm(request.POST)
        if form.is_valid():
            workout = form.save(commit=False)
            workout.user = request.user
            workout.save()
            return redirect("workout_detail", pk=workout.pk)
    else:
        form = WorkoutForm()
    return render(
        request, "training/workout_form.html", {"form": form, "title": "Nowy trening"}
    )


@login_required
def workout_edit(request, pk):
    workout = get_object_or_404(Workout, pk=pk, user=request.user)
    if request.method == "POST":
        form = WorkoutForm(request.POST, instance=workout)
        if form.is_valid():
            form.save()
            return redirect("workout_detail", pk=workout.pk)
    else:
        form = WorkoutForm(instance=workout)
    return render(
        request, "training/workout_form.html", {"form": form, "title": "Edytuj trening"}
    )


@login_required
@require_POST
def item_delete(request, pk):
    item = get_object_or_404(WorkoutExercise, pk=pk, workout__user=request.user)
    workout_pk = item.workout.pk
    item.delete()
    return redirect("workout_detail", pk=workout_pk)


@login_required
def session_detail(request, pk):
    session = get_object_or_404(WorkoutSession, pk=pk, user=request.user)
    return render(request, "training/session_detail.html", {"session": session})


@login_required
@require_POST
def session_start(request, pk):
    workout = get_object_or_404(Workout, pk=pk, user=request.user)
    active = WorkoutSession.objects.filter(
        user=request.user, finished_at__isnull=True
    ).first()
    if active:
        return redirect("session_detail", pk=active.pk)
    session = workout.start_session()
    return redirect("session_detail", pk=session.pk)


@login_required
@require_POST
def set_update(request, pk):
    s = get_object_or_404(SessionSet, pk=pk, session__user=request.user)
    if s.session.is_active():
        form = SessionSetForm(request.POST, instance=s)
        if form.is_valid():
            s = form.save(commit=False)
            s.done = True
            s.done_at = timezone.now()
            s.save()
    url = reverse("session_detail", args=[s.session.pk])
    return redirect(f"{url}#set-{s.pk}")


@login_required
@require_POST
def session_finish(request, pk):
    session = get_object_or_404(WorkoutSession, pk=pk, user=request.user)
    if session.is_active():
        session.finish()
        new, _, _ = sync(request.user)
        for a in new:
            messages.success(request, f"{a.icon} Odblokowane: {a.title}")
    return redirect("session_detail", pk=session.pk)


@login_required
def session_list(request):
    sessions = WorkoutSession.objects.filter(
        user=request.user,
        finished_at__isnull=False,
    ).order_by("-started_at")
    return render(request, "training/session_list.html", {"sessions": sessions})


@login_required
@require_POST
def session_delete(request, pk):
    session = get_object_or_404(WorkoutSession, pk=pk, user=request.user)
    session.delete()
    return redirect("session_list")


@login_required
@require_POST
def workout_delete(request, pk):
    workout = get_object_or_404(Workout, pk=pk, user=request.user)
    workout.delete()
    return redirect("workout_list")


@login_required
def item_edit(request, pk):
    item = get_object_or_404(WorkoutExercise, pk=pk, workout__user=request.user)
    if request.method == "POST":
        form = WorkoutExerciseForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            return redirect("workout_detail", pk=item.workout.pk)
    else:
        form = WorkoutExerciseForm(instance=item)
    return render(request, "training/item_form.html", {"form": form, "item": item})


@login_required
@require_POST
def item_move(request, pk, direction):
    item = get_object_or_404(WorkoutExercise, pk=pk, workout__user=request.user)
    step = {"up": -1, "down": 1}.get(direction)
    if step is not None:
        item.move(step)
    return redirect("workout_detail", pk=item.workout.pk)


@login_required
@require_POST
def exercise_rest_update(request, pk, exercise_pk):
    session = get_object_or_404(WorkoutSession, pk=pk, user=request.user)

    try:
        seconds = int(request.POST.get("rest_seconds", ""))
    except ValueError:
        seconds = None

    if session.is_active() and seconds is not None and 0 <= seconds <= 600:
        session.sets.filter(exercise_id=exercise_pk).update(rest_seconds=seconds)

    return redirect("session_detail", pk=session.pk)


@login_required
def stats(request):
    return render(
        request,
        "training/stats.html",
        {
            "records": personal_records(request.user),
            "weekly": weekly_volume(request.user),
            "muscles": sets_per_muscle(request.user),
        },
    )


@login_required
def exercise_stats(request, pk):
    exercise = get_object_or_404(Exercise, pk=pk)
    return render(
        request,
        "training/exercise_stats.html",
        {
            "exercise": exercise,
            "progress": exercise_progress(request.user, exercise),
        },
    )

@login_required
def calendar(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    today = timezone.localdate()
    days = cons.workout_days(request.user)
    target = profile.weekly_target
    this_week = cons.weekly_counts(days)[cons.week_start(today)]
    return render(request, "training/calendar.html", {
        "columns": cons.heatmap(days, cons.daily_volume(request.user), profile.planned_weekdays(), today),
        "streak": cons.current_streak(days, target, today),
        "longest": cons.longest_streak(days, target),
        "target": target,
        "this_week": this_week,
        "total": len(days),
    })

@login_required
def wrapped(request, year=None, month=None):
    sessions = wr.load_sessions(request.user)
    today = timezone.localdate()
    if year is None:
        year = sessions[-1].started.year if sessions else today.year
    if not 2000 <= year <= 2100 or (month is not None and not 1 <= month <= 12):
        raise Http404

    start, end = wr.period_bounds(year, month)
    measurements = request.user.measurements
    measurement = (
        measurements.filter(date__lte=end).order_by("-date").first()
        or measurements.order_by("date").first()
    )
    weight = float(measurement.weight_kg) if measurement else None
    profile, _ = Profile.objects.get_or_create(user=request.user)
    _, unlocked, _ = sync(request.user)

    return render(request, "training/wrapped.html", {
        "summary": wr.summarize(sessions, year, month, profile.weekly_target, weight, today),
        "title": f"{wr.MONTHS[month - 1].lower()} {year}" if month else f"rok {year}",
        "year": year,
        "month": month,
        "months": list(enumerate(wr.MONTHS, start=1)),
        "weight": weight,
        "badges": [a for a in ACHIEVEMENTS if a.code in unlocked and start <= unlocked[a.code].date() <= end],
    })