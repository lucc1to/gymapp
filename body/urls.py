from django.urls import path

from . import views

urlpatterns = [
    path("", views.body_dashboard, name="body_dashboard"),
]