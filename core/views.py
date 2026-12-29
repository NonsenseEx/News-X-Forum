from django.shortcuts import render

from forum.models import ForumPost
from news.models import News


def home(request):
    latest_news = News.objects.all()[:6]
    latest_posts = ForumPost.objects.select_related("author", "news")[:5]
    return render(
        request,
        "core/home.html",
        {"latest_news": latest_news, "latest_posts": latest_posts},
    )
