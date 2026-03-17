import json
import urllib.parse
import urllib.request

from django.core.management.base import BaseCommand
from django.db.models import Q

from app.models import MenuItem


def _escape_single_quotes(s: str) -> str:
    # datasets-server where clause uses single-quoted strings.
    return s.replace("'", "''")


def _hf_filter_rows(
    *,
    dataset: str,
    config: str,
    split: str,
    where: str,
    offset: int,
    length: int,
) -> list[dict]:
    """
    Fetch rows from Hugging Face datasets-server using a where clause.

    Example where clause:
      "dish_name"='Pan-fried Dumplings'
    """
    base = "https://datasets-server.huggingface.co/filter"
    params = {
        "dataset": dataset,
        "config": config,
        "split": split,
        "where": where,
        "offset": str(offset),
        "length": str(length),
    }
    url = f"{base}?{urllib.parse.urlencode(params)}"

    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "momo-sync-menu-images/1.1",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.loads(resp.read().decode("utf-8"))

    rows = payload.get("rows") or []
    if not isinstance(rows, list):
        return []
    return rows


def _extract_image_url(row: dict) -> str | None:
    # datasets-server commonly returns {"row": {...}, ...}
    if not isinstance(row, dict):
        return None
    if isinstance(row.get("row"), dict) and isinstance(row["row"].get("image_url"), str):
        return row["row"]["image_url"]
    if isinstance(row.get("image_url"), str):
        return row["image_url"]
    return None


def _fetch_image_urls_for_dish(
    *,
    dataset: str,
    config: str,
    split: str,
    dish_name: str,
    page_size: int,
    max_pages: int,
) -> list[str]:
    # Exact match first.
    escaped = _escape_single_quotes(dish_name)
    where_exact = f"\"dish_name\"='{escaped}'"
    image_urls: list[str] = []

    for page in range(max_pages):
        rows = _hf_filter_rows(
            dataset=dataset,
            config=config,
            split=split,
            where=where_exact,
            offset=page * page_size,
            length=page_size,
        )
        if not rows:
            break
        for r in rows:
            url = _extract_image_url(r)
            if url:
                image_urls.append(url)
        if image_urls:
            break

    if image_urls:
        return image_urls

    # Dumpling-safe fallback: if the name contains "dumpling", try a LIKE query.
    # This protects against returning non-dumpling images.
    if "dumpling" not in dish_name.lower():
        return []

    # This may not be supported on all backends; caller will handle exceptions.
    where_like = "\"dish_name\" LIKE '%Dumplings%'"
    for page in range(max_pages):
        rows = _hf_filter_rows(
            dataset=dataset,
            config=config,
            split=split,
            where=where_like,
            offset=page * page_size,
            length=page_size,
        )
        if not rows:
            break
        for r in rows:
            url = _extract_image_url(r)
            if url:
                image_urls.append(url)
        if image_urls:
            break

    return image_urls


class Command(BaseCommand):
    help = (
        "Populate MenuItem.image_url from Hugging Face MM-Food-100K by matching MenuItem.source_dish_name "
        "(or MenuItem.name) to the dataset dish_name."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--dataset",
            default="Codatta/MM-Food-100K",
            help="Hugging Face dataset repo id (default: Codatta/MM-Food-100K).",
        )
        parser.add_argument(
            "--config",
            default="default",
            help="Dataset config/subset name (default: default).",
        )
        parser.add_argument(
            "--split",
            default="train",
            help="Dataset split (default: train).",
        )
        parser.add_argument(
            "--force",
            action="store_true",
            help="Overwrite existing image_url values (default: only fill blanks/picsum placeholders).",
        )
        parser.add_argument(
            "--page-size",
            type=int,
            default=100,
            help="How many dataset rows to fetch per request (default: 100).",
        )
        parser.add_argument(
            "--max-pages",
            type=int,
            default=20,
            help="Max pages to fetch per dish name (default: 20).",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Print what would change without writing to the database.",
        )

    def handle(self, *args, **options):
        dataset: str = options["dataset"]
        config: str = options["config"]
        split: str = options["split"]
        force: bool = options["force"]
        page_size: int = max(1, int(options["page_size"]))
        max_pages: int = max(1, int(options["max_pages"]))
        dry_run: bool = options["dry_run"]

        qs = MenuItem.objects.all().order_by("id")
        if not force:
            qs = qs.filter(Q(image_url="") | Q(image_url__startswith="https://picsum.photos/"))

        items = list(qs)
        if not items:
            self.stdout.write("No MenuItems to update (all have image_url already).")
            return

        updated = 0
        for item in items:
            candidates: list[str] = []
            if (item.source_dish_name or "").strip():
                candidates.append(item.source_dish_name.strip())
            if (item.name or "").strip() and item.name.strip() not in candidates:
                candidates.append(item.name.strip())

            image_urls: list[str] = []
            matched: str | None = None
            last_error: str | None = None

            for cand in candidates:
                try:
                    image_urls = _fetch_image_urls_for_dish(
                        dataset=dataset,
                        config=config,
                        split=split,
                        dish_name=cand,
                        page_size=page_size,
                        max_pages=max_pages,
                    )
                except Exception as e:
                    last_error = str(e)
                    image_urls = []
                if image_urls:
                    matched = cand
                    break

            if not image_urls:
                if last_error:
                    self.stderr.write(f"Failed for {item.name!r}: {last_error}")
                else:
                    self.stderr.write(f"No dataset images found for {item.name!r} (candidates: {candidates!r}).")
                continue

            new_url = image_urls[0]
            if dry_run:
                self.stdout.write(f"[dry-run] {item.id} {item.name!r}: {new_url} (matched {matched!r})")
            else:
                item.image_url = new_url
                item.save(update_fields=["image_url"])
            updated += 1

        self.stdout.write(f"Updated {updated} MenuItem(s).")

