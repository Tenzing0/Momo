from django.urls import path

from . import views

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
]
