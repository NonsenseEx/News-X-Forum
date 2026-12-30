from django.contrib import admin

from .models import Comment, News, Reaction


@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ("title", "source_name", "category", "is_premium", "published_at")
    list_filter = ("category", "is_premium", "source_name")
    search_fields = ("title", "description", "url")


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("news", "user", "created_at", "is_active")
    list_filter = ("is_active",)
    search_fields = ("body", "user__username")


@admin.register(Reaction)
class ReactionAdmin(admin.ModelAdmin):
    list_display = ("news", "user", "value", "created_at")
    list_filter = ("value",)
    search_fields = ("user__username", "news__title")
