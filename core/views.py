from django.shortcuts import render

from forum.models import ForumPost
from news.categories import resolve_category
from news.models import News


def home(request):
    raw_category = request.GET.get("category", "").strip()
    active_category = resolve_category(raw_category)

    queryset = News.objects.all()
    if active_category:
        queryset = queryset.filter(category=active_category.slug)
    elif raw_category:
        queryset = queryset.filter(category=raw_category)

    latest_news = queryset[:6]
    latest_posts = ForumPost.objects.select_related("author", "news")[:5]
    return render(
        request,
        "core/home.html",
        {
            "latest_news": latest_news,
            "latest_posts": latest_posts,
            "selected_category": active_category.slug if active_category else raw_category,
            "active_category": active_category,
        },
    )