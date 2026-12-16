
"""Locust performance test for five authenticated UniTrack students."""

from itertools import count

from locust import HttpUser, between, task
from locust.exception import StopUser

PASSWORD = "PerfTestOnly123!"
student_numbers = count(1)


class UniTrackStudent(HttpUser):
    wait_time = between(1, 3)

    def on_start(self):
        number = next(student_numbers)

        if number > 5:
            raise StopUser()

        username = f"perf_student_{number}"

        # Fetch the login page to obtain the CSRF cookie.
        response = self.client.get(
            "/accounts/login/",
            name="Login page",
        )

        if response.status_code != 200:
            raise StopUser()

        csrf_token = self.client.cookies.get("csrftoken")

        if not csrf_token:
            raise StopUser()

        # Log in using the seeded performance-test account.
        with self.client.post(
            "/accounts/login/",
            data={
                "username": username,
                "password": PASSWORD,
                "csrfmiddlewaretoken": csrf_token,
            },
            headers={
                "Referer": self.host + "/accounts/login/"
            },
            allow_redirects=False,
            catch_response=True,
            name="Student login",
        ) as response:
            if response.status_code != 302:
                response.failure(
                    f"Login failed with HTTP {response.status_code}"
                )
                raise StopUser()

            response.success()

    def check_page(self, path, label):
        with self.client.get(
            path,
            name=label,
            allow_redirects=False,
            catch_response=True,
        ) as response:
            if response.status_code != 200:
                response.failure(
                    f"Expected HTTP 200, got {response.status_code}"
                )
            else:
                response.success()

    @task(3)
    def dashboard(self):
        self.check_page("/", "Dashboard")

    @task(3)
    def assignments(self):
        self.check_page("/assignments/", "Assignments")

    @task(2)
    def courses(self):
        self.check_page("/courses/", "Courses")

    @task(1)
    def planner(self):
        self.check_page("/planner/", "Planner")

    @task(1)
    def grades(self):
        self.check_page("/grades/", "Grades")
