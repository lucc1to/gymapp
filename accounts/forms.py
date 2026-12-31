from django import forms

from .models import Profile

WEEKDAYS = [
    ("0", "Pon"), ("1", "Wt"), ("2", "Śr"), ("3", "Czw"),
    ("4", "Pt"), ("5", "Sob"), ("6", "Nd"),
]

class ProfileForm(forms.ModelForm):
    training_days = forms.MultipleChoiceField(
        choices=WEEKDAYS,
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label="Dni treningowe (opcjonalnie)",
    )

    class Meta:
        model = Profile
        fields = ["height_cm", "default_rest_seconds", "weekly_target", "training_days"]
        labels = {
            "height_cm": "Wzrost (cm)",
            "default_rest_seconds": "Domyślna przerwa (sekundy)",
            "weekly_target": "Cel: treningów w tygodniu",
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.initial["training_days"] = list(self.instance.training_days)

    def clean_training_days(self):
        return "".join(sorted(self.cleaned_data["training_days"]))

    def clean(self):
        cleaned = super().clean()
        days = cleaned.get("training_days")
        if days: 
            cleaned["weekly_target"] = len(days)
        return cleaned