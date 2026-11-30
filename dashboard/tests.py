
from datetime import time, timedelta

from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone

from courses.models import Course
from assignments.models import Assignment
from grades.models import Grade
from planner.models import StudySession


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


class DashboardContextTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="contextstudent",
            password="TestPass123!"
        )

        self.other = User.objects.create_user(
            username="contextother",
            password="TestPass456!"
        )

        self.course = Course.objects.create(
            user=self.user,
            name="Algorithms",
            code="CS201",
            credits=4,
            semester="Fall 2026"
        )

        self.second_course = Course.objects.create(
            user=self.user,
            name="Physics",
            code="PH101",
            credits=3,
            semester="Fall 2026"
        )

        self.other_course = Course.objects.create(
            user=self.other,
            name="Other Course",
            code="OT101",
            credits=3,
            semester="Fall 2026"
        )

        self.client.force_login(self.user)

    def test_today_sessions_only_contains_todays_own_sessions(self):
        today = timezone.localdate().isoweekday()
        other_day = today % 7 + 1

        later = StudySession.objects.create(
            course=self.course, day_of_week=today,
            start_time=time(14, 0), end_time=time(15, 0), topic="Later"
        )
        earlier = StudySession.objects.create(
            course=self.second_course, day_of_week=today,
            start_time=time(9, 0), end_time=time(10, 30), topic="Earlier"
        )
        StudySession.objects.create(
            course=self.course, day_of_week=other_day,
            start_time=time(9, 0), end_time=time(10, 0), topic="Other day"
        )
        StudySession.objects.create(
            course=self.other_course, day_of_week=today,
            start_time=time(11, 0), end_time=time(12, 0), topic="Not mine"
        )

        response = self.client.get(reverse("home"))

        self.assertEqual(
            response.context["today_sessions"], [earlier, later]
        )
        self.assertEqual(response.context["today_hours"], 2.5)

    def test_dashboard_gpa_matches_gpa_calculator(self):
        Grade.objects.create(course=self.course, letter_grade="AA")
        Grade.objects.create(course=self.second_course, letter_grade="BB")
        Grade.objects.create(course=self.other_course, letter_grade="FF")

        dashboard = self.client.get(reverse("home"))
        calculator = self.client.get(reverse("gpa_calculator"))

        self.assertTrue(dashboard.context["has_grades"])
        self.assertAlmostEqual(dashboard.context["cumulative_gpa"], 25 / 7)
        self.assertEqual(
            dashboard.context["cumulative_gpa"],
            calculator.context["cumulative_gpa"]
        )
        self.assertEqual(
            dashboard.context["gpa_credits"],
            calculator.context["total_credits"]
        )

    def test_has_grades_is_false_without_grades(self):
        response = self.client.get(reverse("home"))

        self.assertFalse(response.context["has_grades"])
        self.assertEqual(response.context["cumulative_gpa"], 0)
        self.assertEqual(response.context["gpa_credits"], 0)

    def test_today_and_tomorrow_are_local_dates(self):
        response = self.client.get(reverse("home"))
        today = timezone.localdate()

        self.assertEqual(response.context["today"], today)
        self.assertEqual(
            response.context["tomorrow"], today + timedelta(days=1)
        )
