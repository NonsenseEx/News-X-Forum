from django.urls import Resolver404, resolve, reverse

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

    return {
        "categories": CATEGORIES,
        "category_base_url": base_url,
        "active_nav": app_name or "core",
    }
