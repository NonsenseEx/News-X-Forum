from django.contrib import admin

from .models import ForumPost, ForumReply


@admin.register(ForumPost)
class ForumPostAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "news", "is_pinned", "is_locked", "created_at")
    list_filter = ("is_pinned", "is_locked")
    search_fields = ("title", "body", "author__username")


@admin.register(ForumReply)
class ForumReplyAdmin(admin.ModelAdmin):
    list_display = ("post", "author", "parent", "created_at")
    search_fields = ("body", "author__username")
