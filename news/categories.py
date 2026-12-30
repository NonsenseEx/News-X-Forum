from dataclasses import dataclass


@dataclass(frozen=True)
class NewsCategory:
    slug: str
    label: str
    gnews_code: str
    lang: str = "en"
    country: str = ""


# Single source of truth for navbar labels, URL slugs and GNews mapping.
# GNews has no "politics" category; "nation" (+ country/lang) is the closest fit.
CATEGORIES: tuple[NewsCategory, ...] = (
    NewsCategory("politica", "Política", "nation", lang="es", country="cl"),
    NewsCategory("negocios", "Negocios", "business"),
    NewsCategory("tecnologia", "Tecnología", "technology"),
    NewsCategory("deporte", "Deporte", "sports"),
    NewsCategory("global", "Global", "world"),
)

CATEGORY_BY_SLUG = {category.slug: category for category in CATEGORIES}


def resolve_category(value: str | None) -> NewsCategory | None:
    """Resolve a Spanish slug or a GNews code to a NewsCategory.

    Returns None for 'general' / empty / unknown values.
    """
    if not value:
        return None
    key = value.strip().lower()
    if key in CATEGORY_BY_SLUG:
        return CATEGORY_BY_SLUG[key]
    for category in CATEGORIES:
        if category.gnews_code == key:
            return category
    return None