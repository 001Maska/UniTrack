from courses.models import Course

from .models import Grade


def calculate_gpa(user):
    """Credit-weighted GPA for one user's courses.

    Used by both the GPA calculator page and the dashboard, so the
    formula lives in one place. Courses without a grade are left out.
    """

    courses = list(
        Course.objects.filter(user=user)
        .order_by("semester", "name")
    )

    grades = Grade.objects.filter(
        course__user=user
    ).select_related("course")

    grade_map = {
        grade.course_id: grade
        for grade in grades
    }

    total_credits = 0
    total_weighted_points = 0
    semester_stats = {}

    for course in courses:

        grade = grade_map.get(course.pk)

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

    return {
        "courses": courses,
        "grade_map": grade_map,
        "cumulative_gpa": cumulative_gpa,
        "total_credits": total_credits,
        "semester_stats": semester_stats,
    }
