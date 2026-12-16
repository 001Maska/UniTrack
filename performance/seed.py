import os
import sys
from datetime import timedelta
from pathlib import Path

# Add the UniTrack project root to Python's import path.
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings_performance"


import django  # noqa: E402

django.setup()

from django.contrib.auth.models import User  # noqa: E402
from django.utils import timezone  # noqa: E402

from assignments.models import Assignment  # noqa: E402
from courses.models import Course  # noqa: E402
from planner.models import StudySession  # noqa: E402

PASSWORD = "PerfTestOnly123!"

for user_number in range(1, 6):
    username = f"perf_student_{user_number}"

    user, _ = User.objects.get_or_create(username=username)
    user.set_password(PASSWORD)
    user.save()

    for course_number in range(1, 5):
        course, _ = Course.objects.get_or_create(
            user=user,
            code=f"PERF{user_number}{course_number}",
            defaults={
                "name": f"Test Course {user_number}-{course_number}",
                "credits": 3,
                "semester": "Performance Test",
            },
        )

        for assignment_number in range(1, 26):
            Assignment.objects.get_or_create(
                course=course,
                title=f"Test Assignment {assignment_number}",
                defaults={
                    "due_date": timezone.localdate()
                    + timedelta(days=assignment_number),
                    "priority": "medium",
                },
            )

        StudySession.objects.get_or_create(
            course=course,
            day_of_week=1,
            start_time="09:00",
            defaults={
                "end_time": "10:00",
                "topic": "Performance Test Session",
            },
        )

print("Test data prepared.")
print("Students:", User.objects.filter(username__startswith="perf_student_").count())
print("Courses:", Course.objects.count())
print("Assignments:", Assignment.objects.count())
print("Study sessions:", StudySession.objects.count())
