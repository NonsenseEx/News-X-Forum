import stripe
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from news.models import News

from .models import Order, UserAccess

# Symbolic one-time price for the MVP (USD cents).
PREMIUM_PRICE_CENTS = 500


@login_required
def create_checkout_session(request, news_pk):
    news = get_object_or_404(News, pk=news_pk)

    # Avoid charging users who already have premium access.
    access, _ = UserAccess.objects.get_or_create(user=request.user)
    if access.has_premium:
        messages.info(request, "You already have premium access.")
        return redirect("news:detail", pk=news.pk)

    order = Order.objects.create(
        user=request.user,
        news=news,
        amount_cents=PREMIUM_PRICE_CENTS,
        status=Order.Status.PENDING,
    )

    success_url = (
        request.build_absolute_uri(reverse("payments:success"))
        + "?session_id={CHECKOUT_SESSION_ID}"
    )
    cancel_url = request.build_absolute_uri(reverse("payments:cancel"))

    stripe.api_key = settings.STRIPE_SECRET_KEY
    try:
        session = stripe.checkout.Session.create(
            mode="payment",
            line_items=[
                {
                    "price_data": {
                        "currency": "usd",
                        "product_data": {
                            "name": f"Premium access - {news.title[:100]}",
                        },
                        "unit_amount": order.amount_cents,
                    },
                    "quantity": 1,
                }
            ],
            metadata={
                "order_id": str(order.pk),
                "user_id": str(request.user.pk),
                "news_id": str(news.pk),
            },
            success_url=success_url,
            cancel_url=cancel_url,
            customer_email=request.user.email or None,
        )
    except stripe.error.StripeError:
        order.status = Order.Status.FAILED
        order.save(update_fields=["status"])
        messages.error(request, "Payment provider error. Please try again.")
        return redirect("news:detail", pk=news.pk)

    order.stripe_session_id = session.id
    order.save(update_fields=["stripe_session_id"])
    return redirect(session.url, code=303)


@login_required
def payment_success(request):
    # UX page only. The webhook is the source of truth for payment confirmation.
    return render(request, "payments/success.html")


@login_required
def payment_cancel(request):
    return render(request, "payments/cancel.html")


@csrf_exempt
@require_POST
def stripe_webhook(request):
    # IMPORTANT: Stripe signature verification requires the raw request body bytes.
    payload = request.body
    sig_header = request.META.get("HTTP_STRIPE_SIGNATURE", "")
    webhook_secret = settings.STRIPE_WEBHOOK_SECRET

    if not webhook_secret:
        return HttpResponseBadRequest("Webhook secret not configured.")

    try:
        event = stripe.Webhook.construct_event(
            payload=payload,
            sig_header=sig_header,
            secret=webhook_secret,
        )
    except ValueError:
        return HttpResponseBadRequest("Invalid payload.")
    except stripe.error.SignatureVerificationError:
        return HttpResponseBadRequest("Invalid signature.")

    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        _handle_checkout_session_completed(session)

    # Return 200 for handled/ignored events to avoid unnecessary Stripe retries.
    return HttpResponse(status=200)


def _handle_checkout_session_completed(session: dict) -> None:
    """
    Mark the Order as paid and grant premium access.
    Idempotent: if the order is already paid, do nothing.
    """
    metadata = session.get("metadata") or {}
    order_id = metadata.get("order_id")
    stripe_session_id = session.get("id")

    order = None
    if order_id:
        order = Order.objects.filter(pk=order_id).first()
    if order is None and stripe_session_id:
        order = Order.objects.filter(stripe_session_id=stripe_session_id).first()
    if order is None:
        return

    # Idempotency guard: do not process the same paid order twice.
    if order.status == Order.Status.PAID:
        return

    order.status = Order.Status.PAID
    order.paid_at = timezone.now()
    if stripe_session_id and not order.stripe_session_id:
        order.stripe_session_id = stripe_session_id
    order.save(update_fields=["status", "paid_at", "stripe_session_id"])

    access, _ = UserAccess.objects.get_or_create(user=order.user)
    if not access.has_premium:
        access.has_premium = True
        access.premium_since = timezone.now()
        access.save(update_fields=["has_premium", "premium_since"])
