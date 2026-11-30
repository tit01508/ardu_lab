from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.template.context import BaseContext
from copy import copy
import django
from .models import Activity, ActivityAttempt, Component, Course, Lesson

# Django 4.2's Context.__copy__ is incompatible with Python 3.14. This
# test-only shim keeps the local evaluator usable; production should use the
# supported Django version declared in requirements.txt (5.2.8+).
if django.VERSION < (5, 2, 8):
    def _copy_context_compat(self):
        duplicate = type(self).__new__(type(self))
        duplicate.__dict__.update(self.__dict__)
        duplicate.dicts = self.dicts[:]
        if hasattr(self, "render_context"):
            duplicate.render_context = copy(self.render_context)
        return duplicate
    BaseContext.__copy__ = _copy_context_compat

User = get_user_model()

class ArduLabTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.course = Course.objects.create(title="Arduino Inicial", slug="arduino-inicial", summary="Primeros pasos", description="Curso de prueba", level="Inicial", published=True)
        cls.lesson = Lesson.objects.create(course=cls.course, title="Placa", body="Contenido", code="void setup() {}")
        cls.activity = Activity.objects.create(course=cls.course, title="setup", prompt="¿Qué ocurre?", options=["Al inicio", "Nunca"], correct_index=0, explanation="setup se ejecuta una vez.")
        cls.component = Component.objects.create(name="LED", category="Salidas", description="Luz", use_case="Indicador")
        cls.user = User.objects.create_user(username="alumna", password="Demo-pass-2026!")

    # Functional cases F01-F18
    def test_F01_home_renders(self):
        self.assertEqual(self.client.get(reverse("home")).status_code, 200)
    def test_F02_course_catalog_lists_published(self):
        r = self.client.get(reverse("courses")); self.assertContains(r, "Arduino Inicial")
    def test_F03_course_search(self):
        r = self.client.get(reverse("courses"), {"q": "Primeros"}); self.assertContains(r, "Arduino Inicial")
    def test_F04_level_filter(self):
        self.assertContains(self.client.get(reverse("courses"), {"nivel": "Inicial"}), "Arduino Inicial")
    def test_F05_course_detail(self):
        self.assertContains(self.client.get(reverse("course_detail", args=[self.course.slug])), "Curso de prueba")
    def test_F06_missing_course_404(self):
        self.assertEqual(self.client.get(reverse("course_detail", args=["no-existe"])).status_code, 404)
    def test_F07_course_shows_lessons_and_code(self):
        r = self.client.get(reverse("course_detail", args=[self.course.slug])); self.assertContains(r, "void setup()")
    def test_F08_component_catalog(self):
        self.assertContains(self.client.get(reverse("components")), "LED")
    def test_F09_component_search(self):
        self.assertContains(self.client.get(reverse("components"), {"q": "Salidas"}), "LED")
    def test_F10_activity_catalog(self):
        self.assertContains(self.client.get(reverse("activities")), "¿Qué ocurre?")
    def test_F11_register_valid_user(self):
        r = self.client.post(reverse("register"), {"username": "nueva", "password1": "Arduino-Study-2026!", "password2": "Arduino-Study-2026!"})
        self.assertEqual(r.status_code, 302); self.assertTrue(User.objects.filter(username="nueva").exists())
    def test_F12_login_valid_user(self):
        self.assertTrue(self.client.login(username="alumna", password="Demo-pass-2026!"))
    def test_F13_dashboard_requires_login(self):
        r = self.client.get(reverse("dashboard")); self.assertEqual(r.status_code, 302); self.assertIn("ingresar", r.url)
    def test_F14_dashboard_shows_own_progress(self):
        ActivityAttempt.objects.create(user=self.user, activity=self.activity, answer_index=0, is_correct=True)
        self.client.force_login(self.user); self.assertContains(self.client.get(reverse("dashboard")), "Correcta")
    def test_F15_submit_answer_saves_feedback(self):
        self.client.force_login(self.user); r = self.client.post(reverse("submit_activity", args=[self.activity.id]), {"answer": "0"})
        self.assertEqual(r.status_code, 302); self.assertTrue(ActivityAttempt.objects.filter(user=self.user, is_correct=True).exists())
    def test_F16_out_of_range_answer_is_rejected(self):
        self.client.force_login(self.user); self.client.post(reverse("submit_activity", args=[self.activity.id]), {"answer": "9"})
        self.assertEqual(ActivityAttempt.objects.count(), 0)
    def test_F17_invalid_answer_is_rejected(self):
        self.client.force_login(self.user); self.client.post(reverse("submit_activity", args=[self.activity.id]), {"answer": "abc"})
        self.assertEqual(ActivityAttempt.objects.count(), 0)
    def test_F18_user_text_is_escaped(self):
        self.course.description = "<script>alert(1)</script>"; self.course.save()
        r = self.client.get(reverse("course_detail", args=[self.course.slug])); self.assertNotContains(r, "<script>alert(1)</script>")

    # Security cases S01-S05
    def test_S01_csrf_blocks_unverified_post(self):
        secure_client = Client(enforce_csrf_checks=True); secure_client.force_login(self.user)
        self.assertEqual(secure_client.post(reverse("submit_activity", args=[self.activity.id]), {"answer": "0"}).status_code, 403)
    def test_S02_admin_denies_anonymous_user(self):
        self.assertEqual(self.client.get("/admin/").status_code, 302)
    def test_S03_unpublished_course_is_not_public(self):
        hidden = Course.objects.create(title="Privado", slug="privado", summary="Oculto", description="No publicar", published=False)
        self.assertEqual(self.client.get(reverse("course_detail", args=[hidden.slug])).status_code, 404)
    def test_S04_unknown_activity_id_returns_404(self):
        self.client.force_login(self.user); self.assertEqual(self.client.post(reverse("submit_activity", args=[999999]), {"answer": "0"}).status_code, 404)
    def test_S05_search_payload_is_treated_as_data(self):
        payload = "' OR 1=1 -- <script>alert(1)</script>"
        r = self.client.get(reverse("courses"), {"q": payload})
        self.assertEqual(r.status_code, 200); self.assertNotContains(r, "<script>alert(1)</script>", html=False)
    def test_S06_progress_does_not_leak_between_accounts(self):
        other = User.objects.create_user(username="otra", password="Demo-pass-2026!")
        ActivityAttempt.objects.create(user=other, activity=self.activity, answer_index=0, is_correct=True)
        self.client.force_login(self.user); response = self.client.get(reverse("dashboard"))
        self.assertNotContains(response, "setup")

