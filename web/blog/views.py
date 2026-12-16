from .models import Post
from django.shortcuts import get_object_or_404, render


def home(request):
    posts = Post.objects.filter(status=Post.Status.PUBLISHED).order_by("-published_at")
    return render(request, "blog/home.html", {"posts": posts})

def post_detail(request, slug):
    post = get_object_or_404(Post, slug=slug, status=Post.Status.PUBLISHED)
    return render(request, "blog/post.html", {"post": post})

# Create your views here.
