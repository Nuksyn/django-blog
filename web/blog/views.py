from django.shortcuts import render
from django.http import HttpResponse

from .models import Post


def home(request):
    posts = Post.objects.filter(status=Post.Status.PUBLISHED)
    titles = ", ".join(post.title for post in posts)
    return HttpResponse(titles)

# Create your views here.
