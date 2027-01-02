from django.http import Http404
from django.shortcuts import render

from forum.models import ForumPost
from news.bento import bento_layout
from news.categories import resolve_category
from news.models import News

from .legal_content import LEGAL_PAGES


def home(request):
    raw_category = request.GET.get("category", "").strip()
    active_category = resolve_category(raw_category)

    queryset = News.objects.all()
    if active_category:
        queryset = queryset.filter(category=active_category.slug)
    elif raw_category:
        queryset = queryset.filter(category=raw_category)

    latest_news = list(queryset[:8])
    latest_posts = ForumPost.objects.select_related("author", "news")[:5]
    return render(
        request,
        "core/home.html",
        {
            "latest_news": latest_news,
            "latest_posts": latest_posts,
            "selected_category": active_category.slug if active_category else raw_category,
            "active_category": active_category,
            **bento_layout(len(latest_news), featured_first=True),
        },
    )


def legal(request, slug):
    page = LEGAL_PAGES.get(slug)
    if page is None:
        raise Http404("Página legal no encontrada.")
    return render(request, "core/legal.html", {"legal_page": page})
