
from django import forms

from courses.models import Course

from .models import StudySession


class StudySessionForm(forms.ModelForm):

    class Meta:
        model = StudySession

        fields = [
            "course",
            "day_of_week",
            "start_time",
            "end_time",
            "topic",
        ]

        widgets = {
            "course": forms.Select(attrs={
                "class": "form-select"
            }),
            "day_of_week": forms.Select(attrs={
                "class": "form-select"
            }),
            "start_time": forms.TimeInput(
                format="%H:%M",
                attrs={
                    "class": "form-control",
                    "type": "time"
                }
            ),
            "end_time": forms.TimeInput(
                format="%H:%M",
                attrs={
                    "class": "form-control",
                    "type": "time"
                }
            ),
            "topic": forms.TextInput(attrs={
                "class": "form-control"
            }),
        }

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)

        self.user = user

        self.fields["course"].queryset = (
            Course.objects.filter(user=user)
        )

    def clean(self):
        cleaned_data = super().clean()

        day = cleaned_data.get("day_of_week")
        start = cleaned_data.get("start_time")
        end = cleaned_data.get("end_time")

        if day is None or start is None or end is None:
            return cleaned_data

        if end <= start:
            raise forms.ValidationError(
                "End time must be later than start time."
            )

        overlapping_sessions = StudySession.objects.filter(
            course__user=self.user,
            day_of_week=day,
            start_time__lt=end,
            end_time__gt=start
        ).exclude(pk=self.instance.pk)

        if overlapping_sessions.exists():
            raise forms.ValidationError(
                "This session overlaps with another study session."
            )

        return cleaned_data
