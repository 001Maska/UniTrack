
from datetime import timedelta

from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone

from courses.models import Course
from assignments.models import Assignment


class DashboardTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="teststudent",
            password="TestPass123!"
        )

        self.course = Course.objects.create(
            user=self.user,
            name="Data Mining",
            code="DM101",
            credits=3,
            semester="Fall 2026"
        )

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 302)

    def test_dashboard_loads_after_login(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "teststudent")

    def test_course_count(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("home"))

        self.assertEqual(
            response.context["total_courses"], 1
        )

    def test_assignment_statistics(self):
        Assignment.objects.create(
            course=self.course,
            title="Finished Task",
            due_date=timezone.localdate(),
            is_completed=True
        )

        Assignment.objects.create(
            course=self.course,
            title="Pending Task",
            due_date=timezone.localdate() + timedelta(days=2)
        )

        self.client.force_login(self.user)

        response = self.client.get(reverse("home"))

        self.assertEqual(
            response.context["total_assignments"], 2
        )

        self.assertEqual(
            response.context["completed_assignments"], 1
        )

        self.assertEqual(
            response.context["pending_assignments"], 1
        )

        self.assertEqual(
            response.context["completion_percentage"], 50
        )

    def test_other_users_data_is_hidden(self):
        other = User.objects.create_user(
            username="anotherstudent",
            password="OtherPass123!"
        )

        Course.objects.create(
            user=other,
            name="Private Course",
            code="PR101",
            credits=3,
            semester="Fall 2026"
        )

        self.client.force_login(self.user)

        response = self.client.get(reverse("home"))

        self.assertEqual(
            response.context["total_courses"], 1
        )

        self.assertNotContains(response, "Private Course")

    def test_overdue_assignment_is_counted(self):
        Assignment.objects.create(
            course=self.course,
            title="Late Task",
            due_date=timezone.localdate() - timedelta(days=1)
        )

        self.client.force_login(self.user)

        response = self.client.get(reverse("home"))

        self.assertEqual(
            response.context["overdue_assignments"], 1
        )

    def test_assignment_due_in_three_days_is_upcoming(self):
        assignment = Assignment.objects.create(
            course=self.course,
            title="Soon Task",
            due_date=timezone.localdate() + timedelta(days=3)
        )

        self.client.force_login(self.user)

        response = self.client.get(reverse("home"))

        self.assertIn(
            assignment, response.context["upcoming_assignments"]
        )
