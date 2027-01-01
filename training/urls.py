from django.urls import path
from . import views

urlpatterns = [
    path("", views.workout_list, name="workout_list"),
    path("workouts/<int:pk>/", views.workout_detail, name="workout_detail"),
    path("workouts/create/", views.workout_create, name="workout_create"),
    path("items/<int:pk>/delete/", views.item_delete, name="item_delete"),
    path("workouts/<int:pk>/start/", views.session_start, name="session_start"),
    path("sessions/<int:pk>/", views.session_detail, name="session_detail"),
    path("sets/<int:pk>/update/", views.set_update, name="set_update"),
    path("sessions/<int:pk>/finish/", views.session_finish, name="session_finish"),
    path("history/", views.session_list, name="session_list"),
    path("sessions/<int:pk>/delete/", views.session_delete, name="session_delete"),
    path("workouts/<int:pk>/delete/", views.workout_delete, name="workout_delete"),
    path("workouts/<int:pk>/edit/", views.workout_edit, name="workout_edit"),
    path("items/<int:pk>/edit/", views.item_edit, name="item_edit"),
    path("items/<int:pk>/move/<str:direction>/", views.item_move, name="item_move"),
    path(
        "sessions/<int:pk>/exercises/<int:exercise_pk>/rest_update/",
        views.exercise_rest_update,
        name="exercise_rest_update",
    ),
    path("stats/", views.stats, name="stats"),
    path("stats/exercise/<int:pk>/", views.exercise_stats, name="exercise_stats"),
    path("calendar/", views.calendar, name="calendar"),
    path("wrapped/", views.wrapped, name="wrapped"),
    path("wrapped/<int:year>/", views.wrapped, name="wrapped_year"),
    path("wrapped/<int:year>/<int:month>/", views.wrapped, name="wrapped_month"),
]
