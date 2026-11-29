
from datetime import timedelta

from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone

from courses.models import Course
from assignments.models import Assignment


class AssignmentSecurityTests(TestCase):

    def setUp(self):
        self.owner = User.objects.create_user(
            username="assignmentowner",
            password="TestPass123!"
        )

        self.other = User.objects.create_user(
            username="assignmentother",
            password="TestPass456!"
        )

        self.course = Course.objects.create(
            user=self.owner,
            name="Private Course",
            code="SEC102",
            credits=3,
            semester="Fall 2026"
        )

        self.assignment = Assignment.objects.create(
            course=self.course,
            title="Private Assignment",
            due_date=timezone.localdate() + timedelta(days=3)
        )

    def test_other_user_cannot_edit_assignment(self):
        self.client.force_login(self.other)

        response = self.client.get(
            reverse("assignment_edit", args=[self.assignment.pk])
        )

        self.assertEqual(response.status_code, 404)

    def test_other_user_cannot_complete_assignment(self):
        self.client.force_login(self.other)

        response = self.client.post(
            reverse("assignment_toggle", args=[self.assignment.pk])
        )

        self.assertEqual(response.status_code, 404)

        self.assignment.refresh_from_db()
        self.assertFalse(self.assignment.is_completed)

    def test_get_request_cannot_toggle_completion(self):
        self.client.force_login(self.owner)

        response = self.client.get(
            reverse("assignment_toggle", args=[self.assignment.pk])
        )

        self.assertEqual(response.status_code, 405)

        self.assignment.refresh_from_db()
        self.assertFalse(self.assignment.is_completed)

    def test_other_user_cannot_assign_to_private_course(self):
        self.client.force_login(self.other)

        response = self.client.post(
            reverse("assignment_add"),
            {
                "course": self.course.pk,
                "title": "Unauthorized Assignment",
                "description": "",
                "due_date": "2026-12-15",
                "priority": "high",
            }
        )

        self.assertEqual(response.status_code, 200)

        self.assertFalse(
            Assignment.objects.filter(
                title="Unauthorized Assignment"
            ).exists()
        )

    def test_other_user_cannot_delete_assignment(self):
        self.client.force_login(self.other)

        response = self.client.post(
            reverse("assignment_delete", args=[self.assignment.pk])
        )

        self.assertEqual(response.status_code, 404)
        self.assertTrue(
            Assignment.objects.filter(pk=self.assignment.pk).exists()
        )

    def test_owner_can_toggle_completion_and_back(self):
        self.client.force_login(self.owner)
        url = reverse("assignment_toggle", args=[self.assignment.pk])

        response = self.client.post(url)
        self.assertRedirects(response, reverse("assignment_list"))
        self.assignment.refresh_from_db()
        self.assertTrue(self.assignment.is_completed)

        self.client.post(url)
        self.assignment.refresh_from_db()
        self.assertFalse(self.assignment.is_completed)


class AssignmentListContextTests(TestCase):

    def test_pending_overdue_and_completed_counts(self):
        user = User.objects.create_user(
            username="countstudent",
            password="TestPass123!"
        )
        other = User.objects.create_user(
            username="countother",
            password="TestPass456!"
        )

        course = Course.objects.create(
            user=user, name="Algorithms", code="CS201",
            credits=4, semester="Fall 2026"
        )
        other_course = Course.objects.create(
            user=other, name="Other Course", code="OT101",
            credits=3, semester="Fall 2026"
        )

        today = timezone.localdate()

        Assignment.objects.create(
            course=course, title="Due today", due_date=today
        )
        Assignment.objects.create(
            course=course, title="Next week",
            due_date=today + timedelta(days=7)
        )
        Assignment.objects.create(
            course=course, title="Late",
            due_date=today - timedelta(days=1)
        )
        Assignment.objects.create(
            course=course, title="Finished late",
            due_date=today - timedelta(days=2), is_completed=True
        )
        Assignment.objects.create(
            course=other_course, title="Not mine",
            due_date=today - timedelta(days=1)
        )

        self.client.force_login(user)
        response = self.client.get(reverse("assignment_list"))

        self.assertEqual(response.context["pending_count"], 2)
        self.assertEqual(response.context["overdue_count"], 1)
        self.assertEqual(response.context["completed_count"], 1)
