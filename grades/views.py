
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from courses.models import Course

from .models import Grade
from .utils import calculate_gpa


@login_required
def gpa_calculator(request):

    if request.method == "POST":

        courses = Course.objects.filter(user=request.user)

        for course in courses:

            letter = request.POST.get(
                f"grade_{course.pk}", ""
            )

            if letter == "":
                Grade.objects.filter(course=course).delete()

            elif letter in Grade.GRADE_POINT_MAP:

                Grade.objects.update_or_create(
                    course=course,
                    defaults={"letter_grade": letter}
                )

        messages.success(
            request, "Your grades have been saved."
        )

        return redirect("gpa_calculator")

    gpa = calculate_gpa(request.user)

    courses = gpa["courses"]
    grade_map = gpa["grade_map"]

    course_rows = []

    for course in courses:

        grade = grade_map.get(course.pk)

        course_rows.append({
            "course": course,
            "letter_grade": grade.letter_grade if grade else "",
            "grade_points": grade.grade_points if grade else None,
        })

    context = {
        "course_rows": course_rows,
        "grade_choices": Grade.GRADE_CHOICES,
        "cumulative_gpa": gpa["cumulative_gpa"],
        "total_credits": gpa["total_credits"],
        "graded_courses": len(grade_map),
        "semester_stats": gpa["semester_stats"],
        "registered_credits": sum(
            course.credits for course in courses
        ),
        "course_count": len(courses),
    }

    return render(
        request, "grades/gpa_calculator.html", context
    )
