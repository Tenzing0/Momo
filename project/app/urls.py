from django.urls import path

from . import views
from . import api

urlpatterns = [
    path("", views.home, name="home"),
    path("reservations/", views.reservations, name="reservations"),
    path("about/", views.about, name="about"),
    path("menu/", views.menu, name="menu"),
    path("cart/", views.cart, name="cart"),
    path("cart/add/<int:item_id>/", views.cart_add, name="cart_add"),
    path("cart/decrease/<int:item_id>/", views.cart_decrease, name="cart_decrease"),
    path("cart/remove/<int:item_id>/", views.cart_remove, name="cart_remove"),
    path("cart/clear/", views.cart_clear, name="cart_clear"),
    path("checkout/", views.checkout, name="checkout"),
    path("order/<int:order_id>/", views.order_confirmation, name="order_confirmation"),
    path("newsletter/subscribe/", views.newsletter_subscribe, name="newsletter_subscribe"),

    # REST API
    path("api/menu/", api.api_menu_list, name="api_menu_list"),
    path("api/menu/<int:item_id>/", api.api_menu_detail, name="api_menu_detail"),
    path("api/reservations/", api.api_reservation_create, name="api_reservation_create"),
    path("api/cart/", api.api_cart, name="api_cart"),
    path("api/cart/add/<int:item_id>/", api.api_cart_add, name="api_cart_add"),
    path("api/cart/remove/<int:item_id>/", api.api_cart_remove, name="api_cart_remove"),
    path("api/cart/clear/", api.api_cart_clear, name="api_cart_clear"),
    path("api/checkout/", api.api_checkout, name="api_checkout"),
    path("api/orders/<int:order_id>/", api.api_order_detail, name="api_order_detail"),
    path("api/newsletter/subscribe/", api.api_newsletter_subscribe, name="api_newsletter_subscribe"),
]
