from django.db import migrations


def seed_menu_items(apps, schema_editor):
    MenuItem = apps.get_model("app", "MenuItem")

    # Prices were randomly chosen once (and then fixed) to keep migrations deterministic.
    # All prices are between $15 and $35 as requested.
    items = [
        ("Pan-fried Dumplings", 2799, "Dumplings with chili oil and soy sauce.", "Pan-fried Dumplings", "dumplings, chili oil, soy sauce"),
        ("Steamed Dumplings", 2499, "Steamed dumplings with ginger and vegetables.", "Steamed Dumplings", "dumpling dough, pork, vegetables, ginger"),
        ("Chili Oil Dumplings", 3199, "Spicy dumplings dressed in chili oil.", "Pan-fried Dumplings", "dumplings, chili oil"),
        ("Soy Sauce Dumplings", 1899, "Savory dumplings with soy sauce dip.", "Pan-fried Dumplings", "dumplings, soy sauce"),
        ("Pork and Ginger Dumplings", 3399, "Pork dumplings with fresh ginger.", "Steamed Dumplings", "pork, ginger, dumpling dough"),
        ("Vegetable Dumplings", 2199, "Vegetable-forward dumplings.", "Steamed Dumplings", "vegetables, dumpling dough"),
        ("Crispy Bottom Dumplings", 2899, "Pan-fried dumplings with a crisp lace.", "Pan-fried Dumplings", "dumplings"),
        ("Boiled Dumplings", 1999, "Classic boiled dumplings.", "Steamed Dumplings", "dumpling dough"),
        ("Fried Dumplings", 2699, "Golden fried dumplings.", "Pan-fried Dumplings", "dumplings"),
        ("Dumpling Soup", 2399, "Warm broth with dumplings.", "Steamed Dumplings", "dumplings"),
        ("Ginger Scallion Dumplings", 2599, "Dumplings with ginger-scallion aroma.", "Steamed Dumplings", "ginger, vegetables"),
        ("Garlic Chili Dumplings", 3099, "Garlic + chili heat over dumplings.", "Pan-fried Dumplings", "chili oil, dumplings"),
        ("Pork and Vegetable Dumplings", 3299, "Pork and vegetables wrapped in dumpling dough.", "Steamed Dumplings", "pork, vegetables, dumpling dough"),
        ("Tea-Smoked Dumplings", 2999, "A light tea-smoke note (inspired by dataset ingredient list).", "Steamed Dumplings", "tea, dumpling dough"),
        ("Spicy Dumplings", 2899, "Medium heat dumplings.", "Pan-fried Dumplings", "chili oil, soy sauce"),
        ("Momo Dumplings", 2599, "Himalayan-style momo dumplings.", "Steamed Dumplings", "dumpling dough"),
        ("Wonton Dumplings", 2799, "Wonton-style dumplings.", "Steamed Dumplings", "dumpling dough"),
        ("Shumai Dumplings", 2999, "Open-top shumai-style dumplings.", "Steamed Dumplings", "dumpling dough"),
        ("Xiao Long Bao Dumplings", 3499, "Soup dumplings (xiao long bao style).", "Steamed Dumplings", "dumpling dough"),
        ("Chewy Dumpling Platter", 1999, "Assorted dumplings, simple and satisfying.", "Pan-fried Dumplings", "dumplings"),
    ]

    MenuItem.objects.bulk_create(
        [
            MenuItem(
                name=name,
                price_cents=price_cents,
                description=description,
                source_dataset="Codatta/MM-Food-100K",
                source_dish_name=source_dish_name,
                source_ingredients=source_ingredients,
            )
            for (name, price_cents, description, source_dish_name, source_ingredients) in items
        ],
        ignore_conflicts=True,
    )


def unseed_menu_items(apps, schema_editor):
    MenuItem = apps.get_model("app", "MenuItem")
    MenuItem.objects.filter(source_dataset="Codatta/MM-Food-100K").delete()


class Migration(migrations.Migration):
    dependencies = [
        ("app", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_menu_items, reverse_code=unseed_menu_items),
    ]

