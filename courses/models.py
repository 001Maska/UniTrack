from django.db import models
from django.contrib.auth.models import User


class Course(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20)
    instructor = models.CharField(max_length=100, blank=True)
    credits = models.PositiveIntegerField(default=3)
    semester = models.CharField(max_length=50)

    def __str__(self):
        return self.name
    
    