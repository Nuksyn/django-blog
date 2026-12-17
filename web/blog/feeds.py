from django.contrib.syndication.views import Feed

from .models import Post


class LatestPostsFeed(Feed):
    title = "Pace & Port"
    link = "/"
    description = "Latest posts"

    def items(self):
        return Post.objects.filter(status=Post.Status.PUBLISHED).order_by("-published_at")[:20]

    def item_title(self, post):
        return post.title

    def item_description(self, post):
        return post.body_html

    def item_pubdate(self, post):
        return post.published_at
