
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET

from .forms import StudySessionForm
from .models import StudySession


@login_required
@require_GET
def planner_list(request):

    sessions = list(
        StudySession.objects.filter(
            course__user=request.user
        ).select_related("course")
    )

    weekly_schedule = {}

    for day_number, day_name in StudySession.DAY_CHOICES:
        weekly_schedule[day_name] = [
            session for session in sessions
            if session.day_of_week == day_number
        ]

    total_minutes = 0

    for session in sessions:
        start = (
            session.start_time.hour * 60
            + session.start_time.minute
        )

        end = (
            session.end_time.hour * 60
            + session.end_time.minute
        )

        total_minutes += end - start

    context = {
        "weekly_schedule": weekly_schedule,
        "total_sessions": len(sessions),
        "total_hours": round(total_minutes / 60, 2),
        "today_name": dict(StudySession.DAY_CHOICES)[
            timezone.localdate().isoweekday()
        ],
    }

    return render(request, "planner/planner_list.html", context)


@login_required
def session_add(request):

    form = StudySessionForm(
        request.POST if request.method == "POST" else None,
        user=request.user
    )

    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("planner_list")

    return render(request, "planner/session_form.html", {
        "form": form,
        "title": "Add Study Session"
    })


@login_required
def session_edit(request, pk):

    session = get_object_or_404(
        StudySession,
        pk=pk,
        course__user=request.user
    )

    form = StudySessionForm(
        request.POST if request.method == "POST" else None,
        instance=session,
        user=request.user
    )

    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("planner_list")

    return render(request, "planner/session_form.html", {
        "form": form,
        "title": "Edit Study Session"
    })


@login_required
def session_delete(request, pk):

    session = get_object_or_404(
        StudySession,
        pk=pk,
        course__user=request.user
    )

    if request.method == "POST":
        session.delete()
        return redirect("planner_list")

    return render(request, "planner/session_delete.html", {
        "session": session
    })
