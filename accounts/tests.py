from django.contrib.auth import get_user
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


VALID_PASSWORD = "StrongPass123!"


class RegistrationTests(TestCase):

    def register(self, username="newstudent", password1=VALID_PASSWORD,
                 password2=VALID_PASSWORD):
        return self.client.post(reverse("register"), {
            "username": username,
            "password1": password1,
            "password2": password2,
        })

    def test_register_page_loads(self):
        response = self.client.get(reverse("register"))
        self.assertEqual(response.status_code, 200)

    def test_valid_registration_creates_user_logs_in_and_redirects(self):
        response = self.register()

        self.assertRedirects(response, reverse("home"))
        self.assertTrue(User.objects.filter(username="newstudent").exists())

        user = get_user(self.client)
        self.assertTrue(user.is_authenticated)
        self.assertEqual(user.username, "newstudent")

    def test_password_is_stored_hashed(self):
        self.register()

        user = User.objects.get(username="newstudent")
        self.assertNotEqual(user.password, VALID_PASSWORD)
        self.assertTrue(user.check_password(VALID_PASSWORD))

    def test_duplicate_username_is_rejected(self):
        User.objects.create_user(username="newstudent", password="OtherPass456!")

        response = self.register()

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors.get("username"))
        self.assertEqual(User.objects.filter(username="newstudent").count(), 1)

    def test_mismatched_passwords_are_rejected(self):
        response = self.register(password2="DifferentPass123!")

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors.get("password2"))
        self.assertFalse(User.objects.filter(username="newstudent").exists())


class LoginLogoutTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="teststudent",
            password=VALID_PASSWORD
        )

    def test_login_with_correct_credentials_redirects_home(self):
        response = self.client.post(reverse("login"), {
            "username": "teststudent",
            "password": VALID_PASSWORD,
        })

        self.assertRedirects(response, reverse("home"))
        self.assertTrue(get_user(self.client).is_authenticated)

    def test_login_with_wrong_password_fails(self):
        response = self.client.post(reverse("login"), {
            "username": "teststudent",
            "password": "WrongPass999!",
        })

        self.assertEqual(response.status_code, 200)
        self.assertFalse(get_user(self.client).is_authenticated)

    def test_logout_via_post_redirects_to_login(self):
        self.client.force_login(self.user)

        response = self.client.post(reverse("logout"))

        self.assertRedirects(response, reverse("login"))
        self.assertFalse(get_user(self.client).is_authenticated)

        dashboard = self.client.get(reverse("home"))
        self.assertRedirects(
            dashboard, f"{reverse('login')}?next={reverse('home')}"
        )


class LoginRequiredTests(TestCase):

    def test_anonymous_users_are_redirected_to_login(self):
        login_url = reverse("login")

        for url in ["/", "/courses/", "/assignments/", "/planner/", "/grades/"]:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertRedirects(response, f"{login_url}?next={url}")
