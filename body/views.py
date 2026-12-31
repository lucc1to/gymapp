from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from .analytics import moving_average, weekly_rate
from .forms import IntakeForm, MeasurementForm
from .models import BodyMeasurement, DailyIntake


@login_required
def body_dashboard(request):
    if request.method == "POST":
        form_class, model = {
            "weight": (MeasurementForm, BodyMeasurement),
            "intake": (IntakeForm, DailyIntake),
        }.get(request.POST.get("kind"), (None, None))

        if form_class:
            form = form_class(request.POST)
            if form.is_valid():
                data = form.cleaned_data
                date = data.pop("date")
                model.objects.update_or_create(user=request.user, date=date, defaults=data)
        return redirect("body_dashboard")

    points = [
        (m.date, float(m.weight_kg))
        for m in BodyMeasurement.objects.filter(user=request.user).order_by("date")
    ]
    trend = moving_average(points)
    chart = [
        {"date": d.strftime("%d.%m"), "weight": w, "trend": round(t, 2)}
        for (d, w), (_, t) in zip(points, moving_average(points))
    ]

    return render(request, "body/dashboard.html", {
        "measurement_form": MeasurementForm(),
        "intake_form": IntakeForm(),
        "measurements": BodyMeasurement.objects.filter(user=request.user).order_by("-date")[:14],
        "intakes": DailyIntake.objects.filter(user=request.user).order_by("-date")[:14],
        "chart": chart,
        "rate": weekly_rate(trend),
    })