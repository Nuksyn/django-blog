from django.test import TestCase

from .models import Category, Post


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
        response = self.client.get("/posts/hello/")
        self.assertEqual(response.status_code, 200)




    def test_draft_post_is_hidden(self):
        Post.objects.create(
            title="Hello",
            slug="hello",
            category=self.category,
            body="Text",
            status=Post.Status.DRAFT,
        )
        response = self.client.get("/posts/hello/")
        self.assertEqual(response.status_code, 404)

        # 2. open its page
        # 3. check the status code

# Create your tests here.
