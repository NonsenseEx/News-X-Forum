from django.conf import settings
from django.db import models

from news.models import News


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PAID = "paid", "Paid"
        FAILED = "failed", "Failed"
        CANCELLED = "cancelled", "Cancelled"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="orders",
    )
    news = models.ForeignKey(
        News,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="orders",
    )
    stripe_session_id = models.CharField(max_length=255, blank=True)
    amount_cents = models.IntegerField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Order #{self.pk} ({self.status}) - {self.user}"

    @property
    def amount_display(self):
        if self.amount_cents % 100 == 0:
            return f"USD {self.amount_cents // 100}.00"
        return f"USD {self.amount_cents / 100:.2f}"


class UserAccess(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="access",
    )
    has_premium = models.BooleanField(default=False)
    premium_since = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name_plural = "User access"

    def __str__(self):
        return f"Access for {self.user} (premium={self.has_premium})"
