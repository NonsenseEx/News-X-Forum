from django.contrib import admin

from .models import Order, UserAccess


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "news", "amount_cents", "status", "created_at", "paid_at")
    list_filter = ("status",)
    search_fields = ("stripe_session_id", "user__username")


@admin.register(UserAccess)
class UserAccessAdmin(admin.ModelAdmin):
    list_display = ("user", "has_premium", "premium_since")
    list_filter = ("has_premium",)
    search_fields = ("user__username",)
