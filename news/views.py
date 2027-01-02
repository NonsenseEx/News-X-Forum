from urllib.parse import quote

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST

from payments.models import UserAccess

from .bento import bento_layout
from .categories import resolve_category
from .forms import CommentForm
from .models import News, Reaction


def _has_premium(user) -> bool:
    if not user.is_authenticated:
        return False
    return UserAccess.objects.filter(user=user, has_premium=True).exists()


def news_list(request):
    raw_category = request.GET.get("category", "").strip()
    active_category = resolve_category(raw_category)

    queryset = News.objects.all()
    if active_category:
        queryset = queryset.filter(category=active_category.slug)
    elif raw_category:
        queryset = queryset.filter(category=raw_category)

    paginator = Paginator(queryset, 8)
    page_obj = paginator.get_page(request.GET.get("page"))
    selected_category = active_category.slug if active_category else raw_category
    featured_first = page_obj.number == 1
    return render(
        request,
        "news/news_list.html",
        {
            "page_obj": page_obj,
            "page_range": paginator.get_elided_page_range(
                number=page_obj.number, on_each_side=1, on_ends=1
            ),
            "pagination_query": f"category={quote(selected_category)}" if selected_category else "",
            "pagination_label": "Paginación de noticias",
            "selected_category": selected_category,
            "active_category": active_category,
            "featured_first": featured_first,
            **bento_layout(len(page_obj), featured_first),
        },
    )


@require_http_methods(["GET", "POST"])
def news_detail(request, pk):
    news = get_object_or_404(News, pk=pk)
    comments = news.comments.filter(is_active=True).select_related("user")
    has_premium_access = _has_premium(request.user)

    if request.method == "POST":
        if not request.user.is_authenticated:
            messages.error(request, "Debes iniciar sesión para comentar.")
            return redirect("accounts:login")

        if not has_premium_access:
            messages.error(request, "Necesitas acceso premium para comentar.")
            return redirect("payments:checkout_news", news_pk=news.pk)

        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.news = news
            comment.user = request.user
            comment.save()
            messages.success(request, "Comentario publicado.")
            return redirect("news:detail", pk=news.pk)
    else:
        form = CommentForm()

    counts = news.reactions.aggregate(
        heart_count=Count("id", filter=Q(value=Reaction.Value.HEART)),
        broken_count=Count("id", filter=Q(value=Reaction.Value.BROKEN)),
        purple_count=Count("id", filter=Q(value=Reaction.Value.PURPLE)),
    )
    user_reaction = None
    if request.user.is_authenticated:
        user_reaction = (
            news.reactions.filter(user=request.user)
            .values_list("value", flat=True)
            .first()
        )

    return render(
        request,
        "news/detail.html",
        {
            "news": news,
            "comments": comments,
            "form": form,
            "has_premium_access": has_premium_access,
            "reaction_counts": counts,
            "user_reaction": user_reaction,
        },
    )


@login_required
@require_POST
def react_to_news(request, pk):
    news = get_object_or_404(News, pk=pk)
    value = (request.POST.get("value") or "").strip()
    valid_values = {choice for choice, _ in Reaction.Value.choices}

    if value not in valid_values:
        messages.error(request, "Reacción no válida.")
        return redirect("news:detail", pk=news.pk)

    has_premium_access = _has_premium(request.user)
    if value == Reaction.Value.PURPLE and not has_premium_access:
        messages.error(request, "El corazón morado es exclusivo para usuarios premium.")
        return redirect("payments:checkout_news", news_pk=news.pk)

    existing = Reaction.objects.filter(news=news, user=request.user).first()
    if existing and existing.value == value:
        existing.delete()
        messages.success(request, "Reacción quitada.")
    elif existing:
        existing.value = value
        existing.save(update_fields=["value"])
        messages.success(request, "Reacción actualizada.")
    else:
        Reaction.objects.create(news=news, user=request.user, value=value)
        messages.success(request, "Reacción registrada.")

    return redirect("news:detail", pk=news.pk)
