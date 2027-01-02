from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from news.models import News
from payments.models import UserAccess

from .forms import ForumPostForm, ForumReplyForm
from .models import ForumPost


def _has_premium(user) -> bool:
    if not user.is_authenticated:
        return False
    return UserAccess.objects.filter(user=user, has_premium=True).exists()


def post_list(request):
    queryset = ForumPost.objects.select_related("author", "news")
    paginator = Paginator(queryset, 10)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(
        request,
        "forum/post_list.html",
        {
            "page_obj": page_obj,
            "page_range": paginator.get_elided_page_range(
                number=page_obj.number, on_each_side=1, on_ends=1
            ),
            "pagination_label": "Paginación del foro",
        },
    )


@login_required
def post_create(request):
    if not _has_premium(request.user):
        messages.error(request, "Necesitas acceso premium para crear posts en el foro.")
        return redirect("payments:checkout")

    news = None
    news_id = request.GET.get("news_id") or request.POST.get("news_id")
    if news_id:
        news = News.objects.filter(pk=news_id).first()

    if request.method == "POST":
        form = ForumPostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.news = news
            post.save()
            messages.success(request, "Post creado.")
            return redirect("forum:detail", pk=post.pk)
    else:
        initial = {}
        if news:
            initial["title"] = f"Discusión: {news.title[:180]}"
        form = ForumPostForm(initial=initial)

    return render(request, "forum/post_form.html", {"form": form, "news": news})


@require_http_methods(["GET", "POST"])
def post_detail(request, pk):
    post = get_object_or_404(ForumPost.objects.select_related("author", "news"), pk=pk)
    replies = post.replies.filter(parent__isnull=True).select_related("author")
    has_premium_access = _has_premium(request.user)

    if request.method == "POST":
        if not request.user.is_authenticated:
            messages.error(request, "Debes iniciar sesión para responder.")
            return redirect("accounts:login")

        if not has_premium_access:
            messages.error(request, "Necesitas acceso premium para responder en el foro.")
            return redirect("payments:checkout")

        if post.is_locked:
            messages.error(request, "Este post está cerrado. No se permiten nuevas respuestas.")
            return redirect("forum:detail", pk=post.pk)

        form = ForumReplyForm(request.POST)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.post = post
            reply.author = request.user
            reply.save()
            messages.success(request, "Respuesta publicada.")
            return redirect("forum:detail", pk=post.pk)
    else:
        form = ForumReplyForm()

    return render(
        request,
        "forum/post_detail.html",
        {"post": post, "replies": replies, "form": form, "has_premium_access": has_premium_access},
    )
