
from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from courses.models import Course
from grades.models import Grade


class GPACalculatorTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="student",
            password="TestPass123!"
        )

        self.course1 = Course.objects.create(
            user=self.user,
            name="Data Mining",
            code="DM101",
            credits=4,
            semester="Fall 2026"
        )

        self.course2 = Course.objects.create(
            user=self.user,
            name="Physics",
            code="PH101",
            credits=3,
            semester="Fall 2026"
        )

        self.client.force_login(self.user)

    def test_gpa_calculation(self):
        Grade.objects.create(
            course=self.course1,
            letter_grade="AA"
        )

        Grade.objects.create(
            course=self.course2,
            letter_grade="BB"
        )

        response = self.client.get(
            reverse("gpa_calculator")
        )

        # (4 * 4.0 + 3 * 3.0) / 7 = 3.5714...
        self.assertAlmostEqual(
            response.context["cumulative_gpa"],
            25 / 7,
            places=4
        )

    def test_ungraded_course_is_excluded(self):
        Grade.objects.create(
            course=self.course1,
            letter_grade="AA"
        )

        response = self.client.get(
            reverse("gpa_calculator")
        )

        self.assertEqual(
            response.context["total_credits"], 4
        )

        self.assertEqual(
            response.context["cumulative_gpa"], 4.0
        )

    def test_ff_grade_counts_as_zero(self):
        Grade.objects.create(
            course=self.course1,
            letter_grade="FF"
        )

        response = self.client.get(
            reverse("gpa_calculator")
        )

        self.assertEqual(
            response.context["total_credits"], 4
        )

        self.assertEqual(
            response.context["cumulative_gpa"], 0
        )

    def test_grade_can_be_saved(self):
        response = self.client.post(
            reverse("gpa_calculator"),
            {
                f"grade_{self.course1.pk}": "BA",
                f"grade_{self.course2.pk}": "",
            }
        )

        self.assertRedirects(
            response, reverse("gpa_calculator")
        )

        self.assertEqual(
            Grade.objects.get(
                course=self.course1
            ).letter_grade,
            "BA"
        )

    def test_other_user_grade_cannot_be_modified(self):
        other = User.objects.create_user(
            username="otherstudent",
            password="OtherPass123!"
        )

        other_course = Course.objects.create(
            user=other,
            name="Private Course",
            code="PR101",
            credits=3,
            semester="Fall 2026"
        )

        Grade.objects.create(
            course=other_course,
            letter_grade="AA"
        )

        self.client.post(
            reverse("gpa_calculator"),
            {
                f"grade_{self.course1.pk}": "BB",
                f"grade_{self.course2.pk}": "",
                f"grade_{other_course.pk}": "FF",
            }
        )

        self.assertEqual(
            Grade.objects.get(
                course=other_course
            ).letter_grade,
            "AA"
        )

    def test_registered_credits_and_course_count(self):
        Grade.objects.create(
            course=self.course1,
            letter_grade="AA"
        )

        response = self.client.get(
            reverse("gpa_calculator")
        )

        self.assertEqual(response.context["registered_credits"], 7)
        self.assertEqual(response.context["course_count"], 2)
        self.assertEqual(response.context["graded_courses"], 1)
