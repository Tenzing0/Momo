from django.db import models


class MenuItem(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    image_url = models.URLField(blank=True, default="")
    price_cents = models.PositiveIntegerField()
    currency = models.CharField(max_length=3, default="USD")

    # Optional provenance, since these items are derived from MM-Food-100K.
    source_dataset = models.CharField(max_length=200, blank=True, default="")
    source_dish_name = models.CharField(max_length=200, blank=True, default="")
    source_ingredients = models.TextField(blank=True, default="")

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    @property
    def price_display(self) -> str:
        return f"${self.price_cents / 100:.2f}"

    def __str__(self) -> str:
        return f"{self.name} ({self.currency} {self.price_cents / 100:.2f})"


class Reservation(models.Model):
    full_name = models.CharField(max_length=200)
    email_address = models.EmailField()
    phone_number = models.CharField(max_length=50)
    number_of_guests = models.PositiveSmallIntegerField()
    date = models.DateField()
    preferred_time = models.TimeField()
    special_request = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["date", "preferred_time", "full_name"]

    def __str__(self) -> str:
        return f"{self.full_name} ({self.date} {self.preferred_time})"


class NewsletterSubscriber(models.Model):
    email_address = models.EmailField(unique=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.email_address
