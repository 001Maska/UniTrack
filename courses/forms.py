from django import forms

from .models import Course


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = [
            "name",
            "code",
            "instructor",
            "credits",
            "semester",
        ]

        widgets = {
            field: forms.TextInput(attrs={"class": "form-control"})
            for field in ["name", "code", "instructor", "semester"]
        }

        widgets["credits"] = forms.NumberInput(
            attrs={"class": "form-control", "min": 1}
        )

    def clean_credits(self):
        credits = self.cleaned_data["credits"]
        if credits < 1:
            raise forms.ValidationError("Credits must be at least 1.")
        return credits