
from datetime import timedelta
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone

from courses.models import Course
from assignments.models import Assignment


@login_required
def home(request):

    today = timezone.localdate()

    courses = Course.objects.filter(user=request.user)

    assignments = Assignment.objects.filter(
        course__user=request.user
    )

    total_courses = courses.count()
    total_assignments = assignments.count()

    completed_assignments = assignments.filter(
        is_completed=True
    ).count()

    pending_assignments = assignments.filter(
        is_completed=False
    ).count()

    overdue_assignments = assignments.filter(
        is_completed=False,
        due_date__lt=today
    ).count()

    upcoming_assignments = assignments.filter(
        is_completed=False,
        due_date__gte=today,
        due_date__lte=today + timedelta(days=7)
    ).order_by("due_date")

    if total_assignments > 0:
        completion_percentage = round(
            completed_assignments / total_assignments * 100
        )
    else:
        completion_percentage = 0

    context = {
        "total_courses": total_courses,
        "total_assignments": total_assignments,
        "completed_assignments": completed_assignments,
        "pending_assignments": pending_assignments,
        "overdue_assignments": overdue_assignments,
        "upcoming_assignments": upcoming_assignments,
        "completion_percentage": completion_percentage,
    }

    return render(
        request, "dashboard/home.html", context
    )
