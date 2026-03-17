# Generated manually (Django 5.2.x) because migrations weren't available in this environment.
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("app", "0003_reservation"),
    ]

    operations = [
        migrations.AddField(
            model_name="menuitem",
            name="image_url",
            field=models.URLField(blank=True, default=""),
        ),
    ]

