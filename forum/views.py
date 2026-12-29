from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from news.models import News

from .forms import ForumPostForm, ForumReplyForm
from .models import ForumPost


def post_list(request):
    queryset = ForumPost.objects.select_related("author", "news")
    paginator = Paginator(queryset, 10)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(request, "forum/post_list.html", {"page_obj": page_obj})


@login_required
def post_create(request):
    # Accept ?news_id=<pk> to prefill title and associate the post with a news item.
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
            messages.success(request, "Post created.")
            return redirect("forum:detail", pk=post.pk)
    else:
        initial = {}
        if news:
            initial["title"] = f"Discussion: {news.title[:180]}"
        form = ForumPostForm(initial=initial)

    return render(request, "forum/post_form.html", {"form": form, "news": news})


@require_http_methods(["GET", "POST"])
def post_detail(request, pk):
    post = get_object_or_404(ForumPost.objects.select_related("author", "news"), pk=pk)
    replies = post.replies.filter(parent__isnull=True).select_related("author")

    if request.method == "POST":
        if not request.user.is_authenticated:
            messages.error(request, "You must be logged in to reply.")
            return redirect("accounts:login")

        if post.is_locked:
            messages.error(request, "This post is locked. New replies are not allowed.")
            return redirect("forum:detail", pk=post.pk)

        form = ForumReplyForm(request.POST)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.post = post
            reply.author = request.user
            reply.save()
            messages.success(request, "Reply posted.")
            return redirect("forum:detail", pk=post.pk)
    else:
        form = ForumReplyForm()

    return render(
        request,
        "forum/post_detail.html",
        {"post": post, "replies": replies, "form": form},
    )
