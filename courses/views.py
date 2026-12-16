
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET

from .forms import CourseForm
from .models import Course


@login_required
@require_GET
def course_list(request):
    user_courses = Course.objects.filter(user=request.user)

    courses = user_courses.annotate(
        pending_count=Count(
            "assignment",
            filter=Q(assignment__is_completed=False)
        )
    )

    total_credits = (
        user_courses.aggregate(total=Sum("credits"))["total"] or 0
    )

    return render(request, "courses/course_list.html", {
        "courses": courses,
        "total_credits": total_credits,
    })


@login_required
def course_add(request):
    form = CourseForm(request.POST if request.method == "POST" else None)

    if request.method == "POST" and form.is_valid():
        course = form.save(commit=False)
        course.user = request.user
        course.save()
        return redirect("course_list")

    return render(request, "courses/course_form.html", {
        "form": form,
        "title": "Add Course"
    })


@login_required
def course_edit(request, pk):
    course = get_object_or_404(Course, pk=pk, user=request.user)

    form = CourseForm(
        request.POST if request.method == "POST" else None,
        instance=course
    )

    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("course_list")

    return render(request, "courses/course_form.html", {
        "form": form,
        "title": "Edit Course"
    })


@login_required
def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk, user=request.user)

    if request.method == "POST":
        course.delete()
        return redirect("course_list")

    return render(request, "courses/course_delete.html", {
        "course": course
    })
