from django.urls import Resolver404, resolve, reverse

from core.legal_content import LEGAL_PAGES

from .categories import CATEGORIES


def categories(request):
    """Expose the category catalog and a contextual base URL to every template."""
    try:
        match = resolve(request.path_info)
        url_name = match.url_name
        app_name = match.app_name
    except Resolver404:
        url_name = None
        app_name = None

    # On the home page, category links filter the home Bento in place.
    # Everywhere else they point to the news catalog.
    base_url = reverse("core:home") if url_name == "home" else reverse("news:list")

    current_app = app_name or "core"
    raw_category = request.GET.get("category", "").strip().lower()
    active_category_slug = "" if raw_category in ("", "general") else raw_category
    return {
        "categories": CATEGORIES,
        "category_base_url": base_url,
        "active_nav": current_app,
        "category_context": current_app in ("core", "news"),
        "show_category_bar": not (app_name == "accounts" and url_name in ("login", "signup")),
        "active_category_slug": active_category_slug,
        "legal_pages": LEGAL_PAGES,
    }
