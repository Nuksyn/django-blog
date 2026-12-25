from django.contrib import admin
from .models import Category, Page, Post, ContactMessage, Image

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

@admin.register(Image)
class ImageAdmin(admin.ModelAdmin):
    list_display = ["title", "markdown", "uploaded_at"]
    readonly_fields = ["markdown"]

    @admin.display(description="Paste into post")
    def markdown(self, obj):
        return f"![{obj.title}]({obj.file.url})" if obj.file else "-"

# Register your models here.
