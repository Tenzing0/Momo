from django.db import migrations


def backfill_menuitem_image_url(apps, schema_editor):
    MenuItem = apps.get_model("app", "MenuItem")

    # Deterministic placeholder image URLs so seeded items have something usable
    # even if we can't fetch real dataset-hosted URLs in this environment.
    for item in MenuItem.objects.filter(image_url="").only("id", "name"):
        seed = f"menuitem-{item.id}"
        item.image_url = f"https://picsum.photos/seed/{seed}/800/600"
        item.save(update_fields=["image_url"])


def reverse_backfill_menuitem_image_url(apps, schema_editor):
    MenuItem = apps.get_model("app", "MenuItem")
    MenuItem.objects.filter(image_url__startswith="https://picsum.photos/seed/menuitem-").update(image_url="")


class Migration(migrations.Migration):
    dependencies = [
        ("app", "0004_menuitem_image_url"),
    ]

    operations = [
        migrations.RunPython(backfill_menuitem_image_url, reverse_code=reverse_backfill_menuitem_image_url),
    ]

