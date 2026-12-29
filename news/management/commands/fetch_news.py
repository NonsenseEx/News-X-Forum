from django.core.management.base import BaseCommand

from news.models import News
from news.services.gnews_client import fetch_top_headlines


class Command(BaseCommand):
    help = "Fetch top headlines from GNews and store them in the database."

    def add_arguments(self, parser):
        parser.add_argument(
            "--category",
            default="general",
            help="GNews category (e.g. general, world, business, technology).",
        )
        parser.add_argument(
            "--max",
            type=int,
            default=10,
            dest="max_articles",
            help="Maximum number of articles to fetch.",
        )

    def handle(self, *args, **options):
        category = options["category"]
        max_articles = options["max_articles"]

        self.stdout.write(f"Fetching up to {max_articles} articles for category=\"{category}\"...")
        articles = fetch_top_headlines(category=category, max_articles=max_articles)

        if not articles:
            self.stdout.write(self.style.WARNING("No articles fetched."))
            return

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

        self.stdout.write(
            self.style.SUCCESS(
                f"Done. Created: {created_count}, Updated: {updated_count}."
            )
        )
