import tempfile
from io import BytesIO
from unittest.mock import patch

from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from PIL import Image as PILImage

from .models import Category, ContactMessage, Image, Page, Post


class PostPageTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Linux", slug="linux")

    def test_published_post_is_visible(self):
        Post.objects.create(
            title="Hello",
            slug="hello",
            category=self.category,
            body="Text",
            status=Post.Status.PUBLISHED,
        )
        response = self.client.get("/linux/hello/")
        self.assertEqual(response.status_code, 200)




    def test_draft_post_is_hidden(self):
        Post.objects.create(
            title="Hello",
            slug="hello",
            category=self.category,
            body="Text",
            status=Post.Status.DRAFT,
        )
        response = self.client.get("/linux/hello/")
        self.assertEqual(response.status_code, 404)

    def test_wrong_address_redirects(self):
        Post.objects.create(
            title="Hello",
            slug="hello",
            category=self.category,
            body="Text",
            status=Post.Status.PUBLISHED,
        )
        response = self.client.get("/banana/hello/")
        self.assertRedirects(response, "/linux/hello/", status_code=301)


    def test_markdown_becomes_html(self):
        Post.objects.create(
            title="Hello",
            slug="hello",
            category=self.category,
            body="## Hello",
            status=Post.Status.PUBLISHED,
        )
        response = self.client.get("/linux/hello/")
        self.assertContains(response, "<h2>Hello</h2>")

    def test_draft_is_not_listed(self):
        Post.objects.create(
            title="Secret",
            slug="secret",
            category=self.category,
            body="## secret",
            status=Post.Status.DRAFT,
        )
        response = self.client.get("/linux/")
        self.assertNotContains(response, "Secret")


class AboutPageTests(TestCase):
    def test_about_shows_text_from_database(self):
        Page.objects.create(title="About me", slug="about", body="## Hello")
        response = self.client.get("/about/")
        self.assertContains(response, "<h2>Hello</h2>")

    def test_about_without_text_is_404(self):
        self.assertEqual(self.client.get("/about/").status_code, 404)


class PrivacyPageTests(TestCase):
    def test_privacy_shows_text_from_database(self):
        Page.objects.create(title="Privacy", slug="privacy", body="## Hello")
        self.assertContains(self.client.get("/privacy/"), "<h2>Hello</h2>")


class NotFoundPageTests(TestCase):
    def test_wrong_address_shows_own_404_page(self):
        response = self.client.get("/nothing-here/")
        self.assertContains(response, "Tux looked everywhere", status_code=404)


class ContactPageTests(TestCase):
    data = {"name": "Ann", "email": "ann@example.com", "message": "Hello!"}

    def test_valid_message_is_emailed(self):
        response = self.client.post("/contact/", self.data)
        self.assertRedirects(response, "/contact/thanks/")
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].reply_to, ["ann@example.com"])
        self.assertIn("Hello!", mail.outbox[0].body)

    def test_wrong_email_sends_nothing(self):
        response = self.client.post("/contact/", self.data | {"email": "ann"})
        self.assertContains(response, "Enter a valid email address")
        self.assertEqual(len(mail.outbox), 0)

    def test_failed_email_still_saves_the_message(self):
        with patch("blog.views.EmailMessage.send", side_effect=ConnectionRefusedError), self.assertLogs("blog.views"):
            response = self.client.post("/contact/", self.data)
        self.assertRedirects(response, "/contact/thanks/")
        saved = ContactMessage.objects.get()  # fails unless there is exactly one
        self.assertEqual(saved.message, "Hello!")
        self.assertEqual(saved.ip_address, "127.0.0.1")

    def test_saves_the_ip_nginx_passes_on(self):
        self.client.post("/contact/", self.data, HTTP_X_REAL_IP="203.0.113.7")
        self.assertEqual(ContactMessage.objects.get().ip_address, "203.0.113.7")

    def test_bot_message_is_not_saved_or_emailed(self):
        with self.assertLogs("blog.views"):
            response = self.client.post("/contact/", self.data | {"website": "lol"})
        self.assertRedirects(response, "/contact/thanks/")
        self.assertEqual(ContactMessage.objects.count(), 0)
        self.assertEqual(len(mail.outbox), 0)



@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class ImageUploadTests(TestCase):
    def upload(self, size, fmt="JPEG"):
        exif = PILImage.Exif()
        exif[0x010F] = "SecretPhone"  # camera make: metadata that must not survive
        buf = BytesIO()
        PILImage.new("RGB", size, "red").save(buf, fmt, exif=exif)
        return Image.objects.create(title="t", file=SimpleUploadedFile(f"photo.{fmt.lower()}", buf.getvalue()))

    def test_big_image_is_shrunk_to_webp_without_metadata(self):
        image = self.upload((3000, 2000))
        with PILImage.open(image.file.path) as saved:
            self.assertEqual(saved.format, "WEBP")
            self.assertEqual(saved.size, (1200, 800))
            self.assertNotIn("exif", saved.info)
        self.assertTrue(image.file.name.endswith(".webp"))

    def test_small_image_keeps_its_size(self):
        image = self.upload((400, 300))
        with PILImage.open(image.file.path) as saved:
            self.assertEqual(saved.size, (400, 300))

    def test_title_edit_does_not_reprocess_the_file(self):
        image = self.upload((400, 300))
        name = image.file.name
        image.title = "new"
        image.save()
        self.assertEqual(image.file.name, name)
