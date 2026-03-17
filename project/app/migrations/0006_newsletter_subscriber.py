# Generated manually (Django 5.2.x) because migrations weren't available in this environment.
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("app", "0005_backfill_menuitem_image_url"),
    ]

    operations = [
        migrations.CreateModel(
            name="NewsletterSubscriber",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("email_address", models.EmailField(max_length=254, unique=True)),
                ("is_active", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"ordering": ["-created_at"]},
        ),
    ]

