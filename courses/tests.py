
from datetime import timedelta

from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone

from assignments.models import Assignment
from courses.models import Course


class CourseSecurityTests(TestCase):

    def setUp(self):
        self.owner = User.objects.create_user(
            username="courseowner",
            password="TestPass123!"
        )

        self.other = User.objects.create_user(
            username="otheruser",
            password="TestPass456!"
        )

        self.course = Course.objects.create(
            user=self.owner,
            name="Private Course",
            code="SEC101",
            credits=3,
            semester="Fall 2026"
        )

    def test_anonymous_user_redirected(self):
        response = self.client.get(reverse("course_list"))
        self.assertEqual(response.status_code, 302)

    def test_other_user_cannot_edit_course(self):
        self.client.force_login(self.other)

        response = self.client.get(
            reverse("course_edit", args=[self.course.pk])
        )

        self.assertEqual(response.status_code, 404)

    def test_other_user_cannot_delete_course(self):
        self.client.force_login(self.other)

        response = self.client.post(
            reverse("course_delete", args=[self.course.pk])
        )

        self.assertEqual(response.status_code, 404)
        self.assertTrue(
            Course.objects.filter(pk=self.course.pk).exists()
        )

    def test_get_request_does_not_delete_course(self):
        self.client.force_login(self.owner)

        response = self.client.get(
            reverse("course_delete", args=[self.course.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            Course.objects.filter(pk=self.course.pk).exists()
        )

    def test_owner_can_add_course(self):
        self.client.force_login(self.owner)

        response = self.client.post(
            reverse("course_add"),
            {
                "name": "Software Engineering",
                "code": "SE301",
                "instructor": "Dr. Smith",
                "credits": 4,
                "semester": "Fall 2026",
            }
        )

        self.assertRedirects(response, reverse("course_list"))

        course = Course.objects.get(code="SE301")
        self.assertEqual(course.user, self.owner)
        self.assertEqual(course.name, "Software Engineering")


class CourseListContextTests(TestCase):

    def setUp(self):
        self.owner = User.objects.create_user(
            username="listowner",
            password="TestPass123!"
        )

        self.other = User.objects.create_user(
            username="listother",
            password="TestPass456!"
        )

        self.algorithms = Course.objects.create(
            user=self.owner, name="Algorithms", code="CS201",
            credits=4, semester="Fall 2026"
        )

        self.physics = Course.objects.create(
            user=self.owner, name="Physics", code="PH101",
            credits=3, semester="Fall 2026"
        )

        self.other_course = Course.objects.create(
            user=self.other, name="Other Course", code="OT101",
            credits=5, semester="Fall 2026"
        )

        due = timezone.localdate() + timedelta(days=5)

        Assignment.objects.create(
            course=self.algorithms, title="Open 1", due_date=due
        )
        Assignment.objects.create(
            course=self.algorithms, title="Open 2", due_date=due
        )
        Assignment.objects.create(
            course=self.algorithms, title="Done", due_date=due,
            is_completed=True
        )
        Assignment.objects.create(
            course=self.other_course, title="Not mine", due_date=due
        )

        self.client.force_login(self.owner)

    def test_pending_count_per_course(self):
        response = self.client.get(reverse("course_list"))

        counts = {
            course.code: course.pending_count
            for course in response.context["courses"]
        }

        self.assertEqual(counts, {"CS201": 2, "PH101": 0})

    def test_total_credits_only_counts_own_courses(self):
        response = self.client.get(reverse("course_list"))

        self.assertEqual(response.context["total_credits"], 7)
