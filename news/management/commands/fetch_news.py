import time

from django.core.management.base import BaseCommand

from news.categories import CATEGORIES
from news.models import News
from news.services.gnews_client import (
    GNewsQuotaError,
    GNewsRateLimitError,
    fetch_top_headlines,
)

# GNews Free plan allows 1 request per second.
REQUEST_DELAY_SECONDS = 1.1


class Command(BaseCommand):
    help = "Fetch top headlines from GNews and store them in the database."

    def add_arguments(self, parser):
        parser.add_argument(
            "--category",
            default="general",
            help="Spanish slug (politica, negocios, tecnologia, deporte, global) or GNews code.",
        )
        parser.add_argument(
            "--max",
            type=int,
            default=10,
            dest="max_articles",
            help="Maximum number of articles to fetch per category (max 10 on GNews Free).",
        )
        parser.add_argument(
            "--all-categories",
            action="store_true",
            help="Fetch all configured categories with one command.",
        )
        parser.add_argument(
            "--only-missing",
            action="store_true",
            help="With --all-categories, fetch only categories that have no news yet (saves quota).",
        )

    def handle(self, *args, **options):
        max_articles = options["max_articles"]
        if options["all_categories"]:
            targets = [c.slug for c in CATEGORIES]
            if options["only_missing"]:
                existing = set(
                    News.objects.values_list("category", flat=True).distinct()
                )
                targets = [slug for slug in targets if slug not in existing]
                if not targets:
                    self.stdout.write(self.style.SUCCESS("All categories already have news."))
                    return
        else:
            targets = [options["category"]]

        total_created = 0
        total_updated = 0
        total_fetched = 0

        for index, target in enumerate(targets):
            if index > 0:
                time.sleep(REQUEST_DELAY_SECONDS)

            self.stdout.write(f'Fetching up to {max_articles} articles for category="{target}"...')
            try:
                articles = fetch_top_headlines(category=target, max_articles=max_articles)
            except GNewsQuotaError:
                self.stderr.write(
                    self.style.ERROR(
                        "Cuota diaria de GNews agotada (403). "
                        "El reset es a las 00:00 UTC (21:00 en Chile continental)."
                    )
                )
                break
            except GNewsRateLimitError:
                self.stderr.write(
                    self.style.WARNING(
                        "Límite de ráfaga de GNews (429): 1 petición por segundo. "
                        "Espera 1 segundo y vuelve a intentar (--only-missing ahorra cuota)."
                    )
                )
                continue

            if not articles:
                self.stdout.write(self.style.WARNING(f'  Sin artículos para "{target}".'))
                continue

            created, updated = self._save_articles(articles)
            total_created += created
            total_updated += updated
            total_fetched += len(articles)
            self.stdout.write(
                self.style.SUCCESS(f'  "{target}": creadas {created}, actualizadas {updated}.')
            )

        if total_fetched == 0:
            self.stdout.write(self.style.WARNING("No se obtuvieron artículos."))
            return

        self.stdout.write(
            self.style.SUCCESS(
                f"Listo. Total creadas: {total_created}, actualizadas: {total_updated}."
            )
        )

    def _save_articles(self, articles):
        created_count = 0
        updated_count = 0

        for item in articles:
            _, created = News.objects.update_or_create(
                url=item["url"],
                defaults={
                    "title": item["title"],
                    "description": item["description"],
                    "content": item["content"],
                    "image_url": item["image_url"],
                    "source_name": item["source_name"],
                    "published_at": item["published_at"],
                    "category": item["category"],
                },
            )
            if created:
                created_count += 1
            else:
                updated_count += 1

        return created_count, updated_count