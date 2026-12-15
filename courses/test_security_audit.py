
from datetime import date, time

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from assignments.models import Assignment
from courses.models import Course
from planner.models import StudySession


class CrossUserSecurityTests(TestCase):
    """Verify that one student cannot access another student's resources."""

    def setUp(self):
        self.owner = User.objects.create_user(
            username="security_owner",
            password="StrongTestPass123!",
        )

        self.attacker = User.objects.create_user(
            username="security_attacker",
            password="StrongTestPass456!",
        )

        self.course = Course.objects.create(
            user=self.owner,
            name="Private Algorithms",
            code="SEC201",
            credits=3,
            semester="Fall 2026",
        )

        self.assignment = Assignment.objects.create(
            course=self.course,
            title="Private Assignment",
            due_date=date(2027, 1, 20),
        )

        self.session = StudySession.objects.create(
            course=self.course,
            day_of_week=1,
            start_time=time(9, 0),
            end_time=time(10, 0),
            topic="Private Study Session",
        )

        self.client.force_login(self.attacker)

    def test_other_user_cannot_edit_assignment(self):
        response = self.client.get(
            reverse("assignment_edit", args=[self.assignment.pk])
        )
        self.assertEqual(response.status_code, 404)

    def test_other_user_cannot_delete_assignment(self):
        response = self.client.post(
            reverse("assignment_delete", args=[self.assignment.pk])
        )

        self.assertEqual(response.status_code, 404)
        self.assertTrue(
            Assignment.objects.filter(pk=self.assignment.pk).exists()
        )

    def test_other_user_cannot_toggle_assignment(self):
        response = self.client.post(
            reverse("assignment_toggle", args=[self.assignment.pk])
        )

        self.assertEqual(response.status_code, 404)
        self.assignment.refresh_from_db()
        self.assertFalse(self.assignment.is_completed)

    def test_other_user_cannot_edit_study_session(self):
        response = self.client.get(
            reverse("session_edit", args=[self.session.pk])
        )

        self.assertEqual(response.status_code, 404)

    def test_other_user_cannot_delete_study_session(self):
        response = self.client.post(
            reverse("session_delete", args=[self.session.pk])
        )

        self.assertEqual(response.status_code, 404)
        self.assertTrue(
            StudySession.objects.filter(pk=self.session.pk).exists()
        )

    def test_other_user_cannot_edit_course(self):
        response = self.client.get(
            reverse("course_edit", args=[self.course.pk])
        )

        self.assertEqual(response.status_code, 404)

    def test_other_user_cannot_delete_course(self):
        response = self.client.post(
            reverse("course_delete", args=[self.course.pk])
        )

        self.assertEqual(response.status_code, 404)
        self.assertTrue(
            Course.objects.filter(pk=self.course.pk).exists()
        )
