from django.test import TestCase

from .models import Category, Page, Post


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
        self.assertRedirects(response, "/linux/hello/")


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


# Create your tests here.
