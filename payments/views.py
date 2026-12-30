from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from news.models import News

from .models import Order, UserAccess

# Pago único simulado (sin dinero real). Referencia: USD 1.00.
PREMIUM_PRICE_CENTS = 100
PREMIUM_PRICE_LABEL = "USD 1.00 (simulado)"


@login_required
@require_http_methods(["GET", "POST"])
def checkout(request, news_pk=None):
    """Checkout local simulado: confirma el pago y activa premium sin proveedor externo."""
    news = get_object_or_404(News, pk=news_pk) if news_pk is not None else None
    next_url = reverse("news:detail", kwargs={"pk": news.pk}) if news else reverse("accounts:profile")

    access, _ = UserAccess.objects.get_or_create(user=request.user)
    if access.has_premium:
        messages.info(request, "Ya tienes acceso premium activo.")
        return redirect(next_url)

    key_required = bool(getattr(settings, "PREMIUM_ACCESS_KEY", ""))

    if request.method == "POST":
        provided_key = request.POST.get("access_key", "").strip()
        if key_required and provided_key != settings.PREMIUM_ACCESS_KEY:
            messages.error(request, "La clave de acceso no es válida.")
            return render(
                request,
                "payments/checkout.html",
                {
                    "news": news,
                    "price_label": PREMIUM_PRICE_LABEL,
                    "key_required": key_required,
                    "provided_key": provided_key,
                },
                status=400,
            )

        order = Order.objects.create(
            user=request.user,
            news=news,
            amount_cents=PREMIUM_PRICE_CENTS,
            status=Order.Status.PAID,
            paid_at=timezone.now(),
        )
        if not access.has_premium:
            access.has_premium = True
            access.premium_since = timezone.now()
            access.save(update_fields=["has_premium", "premium_since"])

        messages.success(request, "Pago simulado confirmado. Ya tienes acceso premium.")
        return redirect(f"{reverse('payments:success')}?order_id={order.pk}")

    return render(
        request,
        "payments/checkout.html",
        {
            "news": news,
            "price_label": PREMIUM_PRICE_LABEL,
            "key_required": key_required,
            "provided_key": "",
        },
    )


@login_required
def payment_success(request):
    order = None
    order_id = request.GET.get("order_id")
    if order_id:
        order = Order.objects.filter(pk=order_id, user=request.user).select_related("news").first()
    access, _ = UserAccess.objects.get_or_create(user=request.user)
    return render(
        request,
        "payments/success.html",
        {"order": order, "access": access, "price_label": PREMIUM_PRICE_LABEL},
    )


@login_required
def payment_cancel(request):
    order = None
    order_id = request.GET.get("order_id")
    if order_id:
        order = Order.objects.filter(pk=order_id, user=request.user).select_related("news").first()
    return render(
        request,
        "payments/cancel.html",
        {"order": order, "price_label": PREMIUM_PRICE_LABEL},
    )
