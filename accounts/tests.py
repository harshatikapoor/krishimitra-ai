from unittest import mock
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
import io, tempfile
from PIL import Image
from analysis import ai
from analysis.models import ImageAnalysis

def jpeg():
    b = io.BytesIO(); Image.new("RGB", (50, 50), "green").save(b, "JPEG")
    return SimpleUploadedFile("leaf.jpg", b.getvalue(), "image/jpeg")

@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class JourneyTests(TestCase):
    """The Gemini call is replaced by a stub ONLY inside these tests, so we can test our own code without an API key."""
    def register(self, contact="9999999999"):
        return self.client.post(reverse("register"), {"name": "Ramesh", "contact": contact, "password1": "Str0ng!pass77",
            "password2": "Str0ng!pass77", "country": "India", "state": "Gujarat", "district": "Anand", "village": "Karamsad", "language": "gu"})

    def test_register_dashboard(self):
        self.assertRedirects(self.register(), reverse("dashboard"))
        self.assertContains(self.client.get(reverse("dashboard")), "Ramesh")

    def test_login_required(self):
        self.assertEqual(self.client.get(reverse("analyze")).status_code, 302)

    def test_upload_validation_and_privacy(self):
        self.register()
        bad = SimpleUploadedFile("x.jpg", b"not an image", "image/jpeg")
        r = self.client.post(reverse("analyze"), {"category": "crop", "photos": bad})
        self.assertContains(r, "not a valid photo")
        fake = {k: [] for k in ai.LISTS}; fake.update(possible_problem="Test problem", severity="low", confidence_explanation="x",
                category="crop", image_quality_ok=True, needs_lab_testing=False, expert_confirmation_required=True)
        with mock.patch("analysis.ai.analyze_images", return_value=fake):
            r = self.client.post(reverse("analyze"), {"category": "crop", "crop_type": "cotton", "photos": jpeg()})
        a = ImageAnalysis.objects.get()
        self.assertRedirects(r, reverse("analysis_result", args=[a.pk]))
        self.assertContains(self.client.get(reverse("analysis_result", args=[a.pk])), "Test problem")
        img = a.images.first()
        self.assertEqual(self.client.get(reverse("analysis_image", args=[img.pk])).status_code, 200)
        self.client.logout(); self.register("other@example.com")   # a different farmer
        self.assertEqual(self.client.get(reverse("analysis_result", args=[a.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse("analysis_image", args=[img.pk])).status_code, 404)

    def test_missing_key_shows_friendly_error(self):
        self.register()
        with override_settings(GEMINI_API_KEY=""):
            self.client.post(reverse("analyze"), {"category": "soil", "photos": jpeg()})
        self.assertIn("API key is missing", ImageAnalysis.objects.get().error)

    def test_chat_missing_key(self):
        self.register()
        with override_settings(GEMINI_API_KEY=""):
            r = self.client.post(reverse("chat_send"), {"message": "hi"}, content_type="application/json")
        self.assertEqual(r.status_code, 502)
