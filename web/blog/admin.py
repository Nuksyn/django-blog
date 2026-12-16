from django.contrib import admin
from .models import Category, Page, Post


admin.site.register(Category)
admin.site.register(Page)
@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ["title", "category", "status", "published_at"]

# Register your models here.
