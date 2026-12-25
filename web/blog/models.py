from django.db import models
from django.urls import reverse
from django.utils import timezone
import markdown



class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)  

    parent = models.ForeignKey(
        "self",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="children",
    )

    def __str__(self):
        return self.name

    def get_path(self):
        if self.parent is None:
            return self.slug

        return f"{self.parent.get_path()}/{self.slug}"

    def get_absolute_url(self):
        return reverse("page", args=[self.get_path()])

    def published_posts(self):
        return self.posts.filter(status=Post.Status.PUBLISHED).order_by("-published_at")


class Post(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"
        
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="posts",
    )
    body = models.TextField()
    body_html = models.TextField(blank=True, editable=False)
    published_at = models.DateTimeField(null=True, blank=True)

    status = models.CharField(max_length=10, choices=Status, default=Status.DRAFT)

    def save(self, *args, **kwargs):
        if self.status == self.Status.PUBLISHED and self.published_at is None:
            self.published_at = timezone.now()
        self.body_html = markdown.markdown(self.body, extensions=["extra"])
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("page", args=[f"{self.category.get_path()}/{self.slug}"])


    def __str__(self):
        return self.title


class Page(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    body = models.TextField()
    body_html = models.TextField(blank=True, editable=False)

    def save(self, *args, **kwargs):
        self.body_html = markdown.markdown(self.body, extensions=["extra"])
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return f"{self.name} <{self.email}>"
class Image(models.Model):
    title = models.CharField(max_length=200)
    file = models.ImageField(upload_to="posts/%Y/%m/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title