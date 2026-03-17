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


class Order(models.Model):
    STATUS_PENDING = "pending"
    STATUS_PAID = "paid"
    STATUS_FAILED = "failed"
    STATUS_CANCELLED = "cancelled"

    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_PAID, "Paid"),
        (STATUS_FAILED, "Failed"),
        (STATUS_CANCELLED, "Cancelled"),
    ]

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    currency = models.CharField(max_length=3, default="USD")
    subtotal_cents = models.PositiveIntegerField()
    total_cents = models.PositiveIntegerField()

    customer_name = models.CharField(max_length=200, blank=True, default="")
    customer_email = models.EmailField(blank=True, default="")

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    @property
    def total_display(self) -> str:
        return f"${self.total_cents / 100:.2f}"

    def __str__(self) -> str:
        return f"Order #{self.id} ({self.status})"


class OrderItem(models.Model):
    order = models.ForeignKey("Order", on_delete=models.CASCADE, related_name="items")
    menu_item = models.ForeignKey("MenuItem", on_delete=models.SET_NULL, null=True, blank=True)

    name = models.CharField(max_length=200)
    unit_price_cents = models.PositiveIntegerField()
    quantity = models.PositiveIntegerField()
    line_total_cents = models.PositiveIntegerField()

    @property
    def line_total_display(self) -> str:
        return f"${self.line_total_cents / 100:.2f}"

    def __str__(self) -> str:
        return f"{self.name} x{self.quantity}"


class PaymentAttempt(models.Model):
    STATUS_SUCCEEDED = "succeeded"
    STATUS_FAILED = "failed"

    STATUS_CHOICES = [
        (STATUS_SUCCEEDED, "Succeeded"),
        (STATUS_FAILED, "Failed"),
    ]

    order = models.ForeignKey("Order", on_delete=models.CASCADE, related_name="payments")
    provider = models.CharField(max_length=50, default="dummy")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    amount_cents = models.PositiveIntegerField()
    currency = models.CharField(max_length=3, default="USD")
    card_last4 = models.CharField(max_length=4, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    failure_reason = models.CharField(max_length=200, blank=True, default="")

    def __str__(self) -> str:
        return f"PaymentAttempt #{self.id} ({self.status})"
