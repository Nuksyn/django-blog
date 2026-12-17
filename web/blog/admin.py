from django.contrib import admin
from .models import Category, Page, Post, ContactMessage


admin.site.register(Category)
admin.site.register(Page)
@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ["title", "category", "status", "published_at"]
@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ["name", "email", "ip_address", "created_at"]
    readonly_fields = ["name", "email", "message", "ip_address", "created_at"]
    ordering = ["-created_at"]

# Register your models here.
