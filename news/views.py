from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms import CommentForm
from .models import News


def news_list(request):
    queryset = News.objects.all()
    category = request.GET.get("category")
    if category:
        queryset = queryset.filter(category=category)

    paginator = Paginator(queryset, 10)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(request, "news/news_list.html", {"page_obj": page_obj, "category": category})


@require_http_methods(["GET", "POST"])
def news_detail(request, pk):
    news = get_object_or_404(News, pk=pk)
    comments = news.comments.filter(is_active=True).select_related("user")

    if request.method == "POST":
        # Login is required to comment (page itself remains public).
        if not request.user.is_authenticated:
            messages.error(request, "You must be logged in to comment.")
            return redirect("accounts:login")

        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.news = news
            comment.user = request.user
            comment.save()
            messages.success(request, "Comment posted.")
            return redirect("news:detail", pk=news.pk)
    else:
        form = CommentForm()

    return render(
        request,
        "news/detail.html",
        {"news": news, "comments": comments, "form": form},
    )
