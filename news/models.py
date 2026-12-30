from django.conf import settings
from django.db import models


class News(models.Model):
    title = models.CharField(max_length=500)
    description = models.TextField(blank=True)
    content = models.TextField(blank=True)
    url = models.URLField(max_length=1000, unique=True)  # unique for dedupe on fetch
    image_url = models.URLField(max_length=1000, blank=True)
    source_name = models.CharField(max_length=255, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    category = models.CharField(max_length=100, blank=True, default="general")
    is_premium = models.BooleanField(default=False)
    fetched_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-published_at", "-fetched_at"]
        verbose_name_plural = "News"

    def __str__(self):
        return self.title


class Comment(models.Model):
    news = models.ForeignKey(
        News,
        on_delete=models.CASCADE,
        related_name="comments",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="news_comments",
    )
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"Comment by {self.user} on news #{self.news_id}"


class Reaction(models.Model):
    class Value(models.TextChoices):
        HEART = "heart", "Coraz?n"
        BROKEN = "broken_heart", "Coraz?n roto"
        PURPLE = "purple_heart", "Coraz?n morado"

    news = models.ForeignKey(
        News,
        on_delete=models.CASCADE,
        related_name="reactions",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="news_reactions",
    )
    value = models.CharField(max_length=20, choices=Value.choices)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["news", "user"], name="unique_news_user_reaction"),
        ]

    def __str__(self):
        return f"{self.user} {self.value} on news #{self.news_id}"
