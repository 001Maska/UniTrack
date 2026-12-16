
from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.http import require_GET

from assignments.models import Assignment
from courses.models import Course
from grades.utils import calculate_gpa
from planner.models import StudySession


@login_required
@require_GET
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

    today_sessions = list(
        StudySession.objects.filter(
            course__user=request.user,
            day_of_week=today.isoweekday()
        ).select_related("course").order_by("start_time")
    )

    today_minutes = 0

    for session in today_sessions:
        start = (
            session.start_time.hour * 60
            + session.start_time.minute
        )

        end = (
            session.end_time.hour * 60
            + session.end_time.minute
        )

        today_minutes += end - start

    gpa = calculate_gpa(request.user)

    context = {
        "total_courses": total_courses,
        "total_assignments": total_assignments,
        "completed_assignments": completed_assignments,
        "pending_assignments": pending_assignments,
        "overdue_assignments": overdue_assignments,
        "upcoming_assignments": upcoming_assignments,
        "completion_percentage": completion_percentage,
        "today": today,
        "tomorrow": today + timedelta(days=1),
        "today_sessions": today_sessions,
        "today_hours": round(today_minutes / 60, 2),
        "cumulative_gpa": gpa["cumulative_gpa"],
        "gpa_credits": gpa["total_credits"],
        "has_grades": bool(gpa["grade_map"]),
    }

    return render(
        request, "dashboard/home.html", context
    )
