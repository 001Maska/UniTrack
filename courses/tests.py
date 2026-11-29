
from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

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
