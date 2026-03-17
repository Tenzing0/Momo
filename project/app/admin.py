from django.contrib import admin

from .models import MenuItem, NewsletterSubscriber, Order, OrderItem, PaymentAttempt, Reservation


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ("name", "currency", "price_cents", "image_url", "is_active", "updated_at")
    list_filter = ("is_active", "currency")
    search_fields = ("name", "description", "source_dish_name", "source_dataset")


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = (
        "full_name",
        "email_address",
        "phone_number",
        "number_of_guests",
        "date",
        "preferred_time",
        "created_at",
    )
    list_filter = ("date",)
    search_fields = ("full_name", "email_address", "phone_number", "special_request")


@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ("email_address", "is_active", "created_at")
    list_filter = ("is_active",)
    search_fields = ("email_address",)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("menu_item", "name", "unit_price_cents", "quantity", "line_total_cents")
    can_delete = False


class PaymentAttemptInline(admin.TabularInline):
    model = PaymentAttempt
    extra = 0
    readonly_fields = ("provider", "status", "amount_cents", "currency", "card_last4", "failure_reason", "created_at")
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "status", "total_cents", "currency", "customer_email", "created_at")
    list_filter = ("status", "currency")
    search_fields = ("customer_email", "customer_name")
    inlines = [OrderItemInline, PaymentAttemptInline]


@admin.register(PaymentAttempt)
class PaymentAttemptAdmin(admin.ModelAdmin):
    list_display = ("id", "order", "status", "amount_cents", "currency", "card_last4", "created_at")
    list_filter = ("status", "currency")
    search_fields = ("order__customer_email", "card_last4")
