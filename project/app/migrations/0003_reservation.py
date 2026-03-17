# Generated manually (Django 5.2.x) because migrations weren't available in this environment.
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("app", "0002_seed_menu_items"),
    ]

    operations = [
        migrations.CreateModel(
            name="Reservation",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("full_name", models.CharField(max_length=200)),
                ("email_address", models.EmailField(max_length=254)),
                ("phone_number", models.CharField(max_length=50)),
                ("number_of_guests", models.PositiveSmallIntegerField()),
                ("date", models.DateField()),
                ("preferred_time", models.TimeField()),
                ("special_request", models.TextField(blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"ordering": ["date", "preferred_time", "full_name"]},
        ),
    ]

