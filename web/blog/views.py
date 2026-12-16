from .models import Post, Category
from django.shortcuts import get_object_or_404, render


def home(request):
    posts = Post.objects.filter(status=Post.Status.PUBLISHED).order_by("-published_at")
    return render(request, "blog/home.html", {"posts": posts})

def post_detail(request, slug):
    post = get_object_or_404(Post, slug=slug, status=Post.Status.PUBLISHED)
    return render(request, "blog/post.html", {"post": post})

def page(request, path):
    slug = path.split("/")[-1]

    category = Category.objects.filter(slug=slug).first()
    if category:
        posts = category.posts.filter(status=Post.Status.PUBLISHED).order_by("-published_at")
        return render(request, "blog/category.html", {"category": category, "posts": posts})

    post = get_object_or_404(Post, slug=slug, status=Post.Status.PUBLISHED)
    return render(request, "blog/post.html", {"post": post})
