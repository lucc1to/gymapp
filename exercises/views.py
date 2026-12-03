from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from .models import Exercise, MuscleGroup


@login_required
def exercise_list(request):
    exercises = Exercise.objects.select_related("primary_muscle")
    query = request.GET.get("q", "").strip()
    region = request.GET.get("region", "")

    if query:
        exercises = exercises.filter(name__icontains=query)
    if region:
        exercises = exercises.filter(primary_muscle__region=region)
    return render(
        request,
        "exercises/exercise_list.html",
        {
            "exercises": exercises,
            "regions": MuscleGroup.Region.choices,
            "query": query,
            "region": region,
        },
    )


@login_required
def exercise_detail(request, pk):
    exercise = get_object_or_404(
        Exercise.objects.select_related("primary_muscle").prefetch_related(
            "secondary_muscles"
        ),
        pk=pk,
    )
    return render(request, "exercises/exercise_detail.html", {"exercise": exercise})
