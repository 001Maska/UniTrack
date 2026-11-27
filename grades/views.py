
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from courses.models import Course
from .models import Grade


@login_required
def gpa_calculator(request):

    courses = list(
        Course.objects.filter(user=request.user)
        .order_by("semester", "name")
    )

    if request.method == "POST":

        for course in courses:

            letter = request.POST.get(
                f"grade_{course.pk}", ""
            )

            if letter == "":
                Grade.objects.filter(course=course).delete()

            elif letter in Grade.GRADE_POINTS:

                Grade.objects.update_or_create(
                    course=course,
                    defaults={"letter_grade": letter}
                )

        messages.success(
            request, "Your grades have been saved."
        )

        return redirect("gpa_calculator")

    grades = Grade.objects.filter(
        course__user=request.user
    ).select_related("course")

    grade_map = {
        grade.course_id: grade
        for grade in grades
    }

    total_credits = 0
    total_weighted_points = 0
    semester_stats = {}
    course_rows = []

    for course in courses:

        grade = grade_map.get(course.pk)

        course_rows.append({
            "course": course,
            "letter_grade": grade.letter_grade if grade else "",
            "grade_points": grade.grade_points if grade else None,
        })

        if grade is None:
            continue

        total_credits += course.credits
        total_weighted_points += grade.weighted_points

        semester = course.semester

        if semester not in semester_stats:
            semester_stats[semester] = {
                "credits": 0,
                "points": 0,
            }

        semester_stats[semester]["credits"] += course.credits

        semester_stats[semester]["points"] += (
            grade.weighted_points
        )

    cumulative_gpa = (
        total_weighted_points / total_credits
        if total_credits > 0 else 0
    )

    for semester, stats in semester_stats.items():

        stats["gpa"] = (
            stats["points"] / stats["credits"]
            if stats["credits"] > 0 else 0
        )

    context = {
        "course_rows": course_rows,
        "grade_choices": Grade.GRADE_CHOICES,
        "cumulative_gpa": cumulative_gpa,
        "total_credits": total_credits,
        "graded_courses": len(grade_map),
        "semester_stats": semester_stats,
    }

    return render(
        request, "grades/gpa_calculator.html", context
    )
