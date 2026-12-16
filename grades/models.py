
from django.db import models

from courses.models import Course


class Grade(models.Model):

    GRADE_CHOICES = [
        ("AA", "AA"),
        ("BA", "BA"),
        ("BB", "BB"),
        ("CB", "CB"),
        ("CC", "CC"),
        ("DC", "DC"),
        ("DD", "DD"),
        ("FD", "FD"),
        ("FF", "FF"),
    ]

    GRADE_POINT_MAP = {
        "AA": 4.0,
        "BA": 3.5,
        "BB": 3.0,
        "CB": 2.5,
        "CC": 2.0,
        "DC": 1.5,
        "DD": 1.0,
        "FD": 0.5,
        "FF": 0.0,
    }

    course = models.OneToOneField(
        Course,
        on_delete=models.CASCADE
    )

    letter_grade = models.CharField(
        max_length=2,
        choices=GRADE_CHOICES
    )

    @property
    def grade_points(self):
        return self.GRADE_POINT_MAP[self.letter_grade]

    @property
    def weighted_points(self):
        return self.course.credits * self.grade_points

    def __str__(self):
        return f"{self.course.name} - {self.letter_grade}"
