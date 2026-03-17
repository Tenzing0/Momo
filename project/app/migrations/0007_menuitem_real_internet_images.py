from django.db import migrations


def set_real_menu_images(apps, schema_editor):
    MenuItem = apps.get_model("app", "MenuItem")

    # Wikimedia Commons "Special:FilePath" links are stable and CDN-backed.
    # Note: These images are licensed on their respective Commons pages.
    mapping = {
        "Pan-fried Dumplings": "https://commons.wikimedia.org/wiki/Special:FilePath/Potstickers.jpg?width=900",
        "Steamed Dumplings": "https://commons.wikimedia.org/wiki/Special:FilePath/Chinese%20Steamed%20Dumplings.jpeg?width=900",
        "Chili Oil Dumplings": "https://commons.wikimedia.org/wiki/Special:FilePath/Dumplings%20in%20Red%20Chili%20Oil.jpg?width=900",
        "Soy Sauce Dumplings": "https://commons.wikimedia.org/wiki/Special:FilePath/Chinese_dumplings_(Jiaozi)_(2196005904).jpg?width=900",
        "Pork and Ginger Dumplings": "https://commons.wikimedia.org/wiki/Special:FilePath/Pork_dumplings_(%E9%AE%AE%E8%82%89%E8%92%B8%E9%A4%83).jpg?width=900",
        "Vegetable Dumplings": "https://commons.wikimedia.org/wiki/Special:FilePath/Vegetable_Dumplings_filled13.jpg?width=900",
        "Crispy Bottom Dumplings": "https://commons.wikimedia.org/wiki/Special:FilePath/Chinese_vegetable_dumpling_potsticker.jpg?width=900",
        "Boiled Dumplings": "https://commons.wikimedia.org/wiki/Special:FilePath/BoiledDumplings.jpg?width=900",
        "Fried Dumplings": "https://commons.wikimedia.org/wiki/Special:FilePath/Fried_dumplings_(5937906975).jpg?width=900",
        "Dumpling Soup": "https://commons.wikimedia.org/wiki/Special:FilePath/FOOD%20Wonton%20Soup.jpg?width=900",
        "Ginger Scallion Dumplings": "https://commons.wikimedia.org/wiki/Special:FilePath/Chinese-style_dumplings_at_home.jpg?width=900",
        "Garlic Chili Dumplings": "https://commons.wikimedia.org/wiki/Special:FilePath/Chinese_Steamed_Dumplings.jpeg?width=900",
        "Pork and Vegetable Dumplings": "https://commons.wikimedia.org/wiki/Special:FilePath/Pork_and_Pork_and_Chive_Dumplings_-_Chinese_Noodle_Restaurant_AUD4.50_per_half_serve.jpg?width=900",
        "Tea-Smoked Dumplings": "https://commons.wikimedia.org/wiki/Special:FilePath/Chinese_dumplings_(Jiaozi)_(2195217717).jpg?width=900",
        "Spicy Dumplings": "https://commons.wikimedia.org/wiki/Special:FilePath/Dumplings%20in%20Red%20Chili%20Oil.jpg?width=900",
        "Momo Dumplings": "https://commons.wikimedia.org/wiki/Special:FilePath/Veg%20Momo%201.jpg?width=900",
        "Wonton Dumplings": "https://commons.wikimedia.org/wiki/Special:FilePath/Wontons.JPG?width=900",
        "Shumai Dumplings": "https://commons.wikimedia.org/wiki/Special:FilePath/Prawn-and-pork-siu-mai.jpg?width=900",
        "Xiao Long Bao Dumplings": "https://commons.wikimedia.org/wiki/Special:FilePath/Six%20Yank%20Sing%20Shanghai%20Dumplings%20(Xiao%20long%20bao)%20(24441687036).jpg?width=900",
        "Chewy Dumpling Platter": "https://commons.wikimedia.org/wiki/Special:FilePath/Chinese_dumplings_(Jiaozi)_(2196005904).jpg?width=900",
    }

    for name, url in mapping.items():
        MenuItem.objects.filter(name=name).update(image_url=url)


def unset_real_menu_images(apps, schema_editor):
    MenuItem = apps.get_model("app", "MenuItem")
    # Best-effort rollback: only clear URLs pointing at Wikimedia Special:FilePath.
    MenuItem.objects.filter(image_url__startswith="https://commons.wikimedia.org/wiki/Special:FilePath/").update(
        image_url=""
    )


class Migration(migrations.Migration):
    dependencies = [
        ("app", "0006_newsletter_subscriber"),
    ]

    operations = [
        migrations.RunPython(set_real_menu_images, reverse_code=unset_real_menu_images),
    ]

