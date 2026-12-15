
from django import forms

from courses.models import Course

from .models import Assignment


class AssignmentForm(forms.ModelForm):

    class Meta:
        model = Assignment

        fields = [
            "course",
            "title",
            "description",
            "due_date",
            "priority",
        ]

        widgets = {
            "course": forms.Select(attrs={
                "class": "form-select"
            }),
            "title": forms.TextInput(attrs={
                "class": "form-control"
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3
            }),
            "due_date": forms.DateInput(
                format="%Y-%m-%d",
                attrs={
                    "class": "form-control",
                    "type": "date"
                }
            ),
            "priority": forms.Select(attrs={
                "class": "form-select"
            }),
        }

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["course"].queryset = (
            Course.objects.filter(user=user)
        )
