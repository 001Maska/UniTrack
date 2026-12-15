
from django.db import models

from courses.models import Course


class StudySession(models.Model):

    DAY_CHOICES = [
        (1, "Monday"),
        (2, "Tuesday"),
        (3, "Wednesday"),
        (4, "Thursday"),
        (5, "Friday"),
        (6, "Saturday"),
        (7, "Sunday"),
    ]

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE
    )

    day_of_week = models.PositiveSmallIntegerField(
        choices=DAY_CHOICES
    )

    start_time = models.TimeField()
    end_time = models.TimeField()
    topic = models.CharField(max_length=200)

    class Meta:
        ordering = ["day_of_week", "start_time"]

    def __str__(self):
        return f"{self.course.name} - {self.get_day_of_week_display()}"
