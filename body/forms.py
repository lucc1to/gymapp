from django import forms

from .models import BodyMeasurement, DailyIntake

class MeasurementForm(forms.ModelForm):
    class Meta:
        model = BodyMeasurement
        fields = ["date", "weight_kg", "body_fat_pct"]
        labels = {"date": "Date", "weight_kg": "Waga (kg)", "body_fat_pct": " Thanka Tłuszczowa (%)"}
        widgets = {"date": forms.DateInput(attrs={"type": "date"})}
class IntakeForm(forms.ModelForm):
    class Meta:
        model = DailyIntake
        fields = ["date", "kcal", "protein_g"]
        labels = {"date": "Data", "kcal": "Kalorie (kcal)", "protein_g": "Białko (g)"}
        widgets = {"date": forms.DateInput(attrs={"type": "date"})}