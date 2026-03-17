from django.contrib import admin

from .models import MenuItem, NewsletterSubscriber, Reservation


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
