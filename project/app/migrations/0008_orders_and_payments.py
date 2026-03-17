# Generated manually (Django 5.2.x) because migrations weren't available in this environment.
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("app", "0007_menuitem_real_internet_images"),
    ]

    operations = [
        migrations.CreateModel(
            name="Order",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("status", models.CharField(choices=[("pending", "Pending"), ("paid", "Paid"), ("failed", "Failed"), ("cancelled", "Cancelled")], default="pending", max_length=20)),
                ("currency", models.CharField(default="USD", max_length=3)),
                ("subtotal_cents", models.PositiveIntegerField()),
                ("total_cents", models.PositiveIntegerField()),
                ("customer_name", models.CharField(blank=True, default="", max_length=200)),
                ("customer_email", models.EmailField(blank=True, default="", max_length=254)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"ordering": ["-created_at"]},
        ),
        migrations.CreateModel(
            name="OrderItem",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=200)),
                ("unit_price_cents", models.PositiveIntegerField()),
                ("quantity", models.PositiveIntegerField()),
                ("line_total_cents", models.PositiveIntegerField()),
                ("menu_item", models.ForeignKey(blank=True, null=True, on_delete=models.deletion.SET_NULL, to="app.menuitem")),
                ("order", models.ForeignKey(on_delete=models.deletion.CASCADE, related_name="items", to="app.order")),
            ],
        ),
        migrations.CreateModel(
            name="PaymentAttempt",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("provider", models.CharField(default="dummy", max_length=50)),
                ("status", models.CharField(choices=[("succeeded", "Succeeded"), ("failed", "Failed")], max_length=20)),
                ("amount_cents", models.PositiveIntegerField()),
                ("currency", models.CharField(default="USD", max_length=3)),
                ("card_last4", models.CharField(blank=True, default="", max_length=4)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("failure_reason", models.CharField(blank=True, default="", max_length=200)),
                ("order", models.ForeignKey(on_delete=models.deletion.CASCADE, related_name="payments", to="app.order")),
            ],
        ),
    ]

