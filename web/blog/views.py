from .models import Page, Post, Category
from django.shortcuts import get_object_or_404, render, redirect


def home(request):
    posts = Post.objects.filter(status=Post.Status.PUBLISHED).order_by("-published_at")
    return render(request, "blog/home.html", {"posts": posts})


def about(request):
    about_page = get_object_or_404(Page, slug="about")
    return render(request, "blog/about.html", {"page": about_page})


def page(request, path):
    slug = path.split("/")[-1]
    section = path.split("/")[0]

    category = Category.objects.filter(slug=slug).first()
    if category:
        if request.path != category.get_absolute_url():
            return redirect(category)
        posts = category.posts.filter(status=Post.Status.PUBLISHED).order_by("-published_at")
        return render(request, [f"blog/{section}_category.html", "blog/category.html"], {"category": category, "posts": posts})

    post = get_object_or_404(Post, slug=slug, status=Post.Status.PUBLISHED)
    if request.path != post.get_absolute_url():
        return redirect(post)
    return render(request, [f"blog/{section}_post.html", "blog/post.html"], {"post": post})
