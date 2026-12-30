from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from payments.models import UserAccess

from .forms import CommentForm
from .models import News


def news_list(request):
    queryset = News.objects.all()
    category = request.GET.get("category")
    if category:
        queryset = queryset.filter(category=category)

    paginator = Paginator(queryset, 10)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(
        request,
        "news/news_list.html",
        {
            "page_obj": page_obj,
            "category": category,
            "featured_first": page_obj.number == 1,
        },
    )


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

    # Premium gate: only users with active premium access can read full premium content.
    has_premium_access = False
    if request.user.is_authenticated:
        has_premium_access = UserAccess.objects.filter(
            user=request.user,
            has_premium=True,
        ).exists()

    can_view_full_content = (not news.is_premium) or has_premium_access

    return render(
        request,
        "news/detail.html",
        {
            "news": news,
            "comments": comments,
            "form": form,
            "can_view_full_content": can_view_full_content,
            "has_premium_access": has_premium_access,
        },
    )
