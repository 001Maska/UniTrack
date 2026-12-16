
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from .forms import AssignmentForm
from .models import Assignment


@login_required
@require_GET
def assignment_list(request):
    assignments = Assignment.objects.filter(
        course__user=request.user
    ).order_by("is_completed", "due_date")

    today = timezone.localdate()

    # Matches the status pills: an incomplete assignment is either
    # overdue (due before today) or pending, never both.
    return render(request, "assignments/assignment_list.html", {
        "assignments": assignments,
        "pending_count": assignments.filter(
            is_completed=False, due_date__gte=today
        ).count(),
        "overdue_count": assignments.filter(
            is_completed=False, due_date__lt=today
        ).count(),
        "completed_count": assignments.filter(
            is_completed=True
        ).count(),
    })


@login_required
def assignment_add(request):
    form = AssignmentForm(
        request.POST if request.method == "POST" else None,
        user=request.user
    )

    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("assignment_list")

    return render(request, "assignments/assignment_form.html", {
        "form": form,
        "title": "Add Assignment"
    })


@login_required
def assignment_edit(request, pk):
    assignment = get_object_or_404(
        Assignment, pk=pk, course__user=request.user
    )

    form = AssignmentForm(
        request.POST if request.method == "POST" else None,
        instance=assignment,
        user=request.user
    )

    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("assignment_list")

    return render(request, "assignments/assignment_form.html", {
        "form": form,
        "title": "Edit Assignment"
    })


@login_required
def assignment_delete(request, pk):
    assignment = get_object_or_404(
        Assignment, pk=pk, course__user=request.user
    )

    if request.method == "POST":
        assignment.delete()
        return redirect("assignment_list")

    return render(request, "assignments/assignment_delete.html", {
        "assignment": assignment
    })


@login_required
@require_POST
def assignment_toggle(request, pk):
    assignment = get_object_or_404(
        Assignment, pk=pk, course__user=request.user
    )

    assignment.is_completed = not assignment.is_completed
    assignment.save()

    return redirect("assignment_list")
