import logging

from django.conf import settings
from django.core.mail import EmailMessage
from django.shortcuts import get_object_or_404, render, redirect

from .forms import ContactForm
from .models import Page, Post, Category, ContactMessage

logger = logging.getLogger(__name__)


def client_ip(request):
    # Nginx sets X-Real-IP to the visitor's address; runserver on the laptop has no Nginx.
    return request.META.get("HTTP_X_REAL_IP", request.META["REMOTE_ADDR"])


def home(request):
    posts = Post.objects.filter(status=Post.Status.PUBLISHED).order_by("-published_at")
    return render(request, "blog/home.html", {"posts": posts})


def about(request):
    about_page = get_object_or_404(Page, slug="about")
    return render(request, "blog/about.html", {"page": about_page})


def privacy(request):
    privacy_page = get_object_or_404(Page, slug="privacy")
    return render(request, "blog/privacy.html", {"page": privacy_page})


def contact(request):
    form = ContactForm(request.POST or None)
    if form.is_valid():
        data = form.cleaned_data
        if data["website"]:  # honeypot: people can't see this field
            logger.warning("Contact form bot from %s", client_ip(request))  # optional
            return redirect("contact_thanks")
        ContactMessage.objects.create(
            name=data["name"],
            email=data["email"],
            message=data["message"],
            ip_address=client_ip(request),
        )
        email = EmailMessage(
            subject="New message from the blog",
            body=f"From: {data['name']} <{data['email']}>\n\n{data['message']}",
            to=[settings.CONTACT_EMAIL],
            reply_to=[data["email"]],
        )
        try:
            email.send()
        except OSError:  # covers SMTP errors, refused connections and timeouts
            logger.exception("Contact email was not sent, the message is in the admin")
        return redirect("contact_thanks")

    return render(request, "blog/contact.html", {"form": form})


def contact_thanks(request):
    return render(request, "blog/contact_thanks.html")


def page(request, path):
    slug = path.split("/")[-1]
    section = path.split("/")[0]

    category = Category.objects.filter(slug=slug).first()
    if category:
        if request.path != category.get_absolute_url():
            return redirect(category, permanent=True)
        posts = category.posts.filter(status=Post.Status.PUBLISHED).order_by("-published_at")
        return render(request, [f"blog/{section}_category.html", "blog/category.html"], {"category": category, "posts": posts})

    post = get_object_or_404(Post, slug=slug, status=Post.Status.PUBLISHED)
    if request.path != post.get_absolute_url():
        return redirect(post, permanent=True)
    return render(request, [f"blog/{section}_post.html", "blog/post.html"], {"post": post})
