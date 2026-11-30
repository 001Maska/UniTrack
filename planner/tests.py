from datetime import date, time
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from courses.models import Course
from planner.models import StudySession


class StudyPlannerTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="planneruser",
            password="TestPass123!"
        )

        self.other = User.objects.create_user(
            username="plannerother",
            password="TestPass456!"
        )

        self.course = Course.objects.create(
            user=self.user,
            name="Algorithms",
            code="CS201",
            credits=4,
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

    def create_session(self, course=None, day=1, start=time(9, 0),
                       end=time(10, 0), topic="Sorting"):
        return StudySession.objects.create(
            course=course or self.course,
            day_of_week=day,
            start_time=start,
            end_time=end,
            topic=topic
        )

    def session_data(self, **overrides):
        data = {
            "course": self.course.pk,
            "day_of_week": 1,
            "start_time": "09:00",
            "end_time": "10:00",
            "topic": "Graphs",
        }
        data.update(overrides)
        return data

    def test_planner_requires_login(self):
        self.client.logout()

        response = self.client.get(reverse("planner_list"))

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('planner_list')}"
        )

    def test_valid_session_is_added_and_listed(self):
        response = self.client.post(
            reverse("session_add"), self.session_data()
        )

        self.assertRedirects(response, reverse("planner_list"))
        self.assertTrue(
            StudySession.objects.filter(topic="Graphs").exists()
        )

        planner = self.client.get(reverse("planner_list"))
        self.assertContains(planner, "Graphs")

    def test_end_time_not_after_start_time_is_rejected(self):
        for end in ["09:00", "08:30"]:
            with self.subTest(end=end):
                response = self.client.post(
                    reverse("session_add"),
                    self.session_data(end_time=end)
                )

                self.assertEqual(response.status_code, 200)
                self.assertContains(
                    response, "End time must be later than start time."
                )
                self.assertEqual(StudySession.objects.count(), 0)

    def test_overlapping_session_is_rejected(self):
        self.create_session(start=time(9, 0), end=time(10, 0))

        response = self.client.post(
            reverse("session_add"),
            self.session_data(start_time="09:30", end_time="10:30")
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response, "This session overlaps with another study session."
        )
        self.assertEqual(StudySession.objects.count(), 1)

    def test_editing_session_does_not_overlap_with_itself(self):
        session = self.create_session(start=time(9, 0), end=time(10, 0))

        response = self.client.post(
            reverse("session_edit", args=[session.pk]),
            self.session_data(
                start_time="09:00", end_time="10:30", topic="Updated"
            )
        )

        self.assertRedirects(response, reverse("planner_list"))

        session.refresh_from_db()
        self.assertEqual(session.end_time, time(10, 30))
        self.assertEqual(session.topic, "Updated")

    def test_other_user_cannot_edit_or_delete_session(self):
        session = self.create_session(course=self.other_course)

        edit = self.client.post(
            reverse("session_edit", args=[session.pk]),
            self.session_data(topic="Hijacked")
        )
        self.assertEqual(edit.status_code, 404)

        delete = self.client.post(
            reverse("session_delete", args=[session.pk])
        )
        self.assertEqual(delete.status_code, 404)

        session.refresh_from_db()
        self.assertEqual(session.topic, "Sorting")

    def test_cannot_add_session_to_other_users_course(self):
        response = self.client.post(
            reverse("session_add"),
            self.session_data(course=self.other_course.pk)
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("course", response.context["form"].errors)
        self.assertEqual(StudySession.objects.count(), 0)

    def test_total_sessions_and_hours(self):
        self.create_session(day=1, start=time(9, 0), end=time(10, 30))
        self.create_session(day=3, start=time(14, 0), end=time(15, 0))
        self.create_session(course=self.other_course, day=2)

        response = self.client.get(reverse("planner_list"))

        self.assertEqual(response.context["total_sessions"], 2)
        self.assertEqual(response.context["total_hours"], 2.5)

    def test_sessions_grouped_by_weekday(self):
        monday = self.create_session(day=1, topic="Monday topic")
        friday = self.create_session(day=5, topic="Friday topic")

        response = self.client.get(reverse("planner_list"))
        schedule = response.context["weekly_schedule"]

        self.assertEqual(schedule["Monday"], [monday])
        self.assertEqual(schedule["Friday"], [friday])
        self.assertEqual(schedule["Tuesday"], [])


class PlannerTodayTests(TestCase):

    def test_today_name_matches_current_weekday(self):
        user = User.objects.create_user(
            username="todayuser",
            password="TestPass123!"
        )
        self.client.force_login(user)

        # 2026-12-02 is a Wednesday.
        with patch(
            "django.utils.timezone.localdate",
            return_value=date(2026, 12, 2)
        ):
            response = self.client.get(reverse("planner_list"))

        self.assertEqual(response.context["today_name"], "Wednesday")
        self.assertIn("Wednesday", response.context["weekly_schedule"])
