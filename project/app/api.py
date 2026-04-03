"""
REST API for the Momo restaurant app.

This module uses Django REST Framework so you get the browsable API UI in the browser.
"""

from rest_framework import serializers, status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .cart import add_item, build_lines, clear as clear_cart, remove_item
from .models import MenuItem, NewsletterSubscriber, Order, OrderItem, PaymentAttempt, Reservation


# ---------------------------------------------------------------------------
# Serializers
# ---------------------------------------------------------------------------


class MenuItemSerializer(serializers.ModelSerializer):
    price_display = serializers.CharField(read_only=True)

    class Meta:
        model = MenuItem
        fields = [
            "id",
            "name",
            "description",
            "image_url",
            "price_cents",
            "price_display",
            "currency",
        ]


class ReservationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = [
            "id",
            "full_name",
            "email_address",
            "phone_number",
            "number_of_guests",
            "date",
            "preferred_time",
            "special_request",
        ]


class CartLineSerializer(serializers.Serializer):
    item_id = serializers.IntegerField(source="item.id")
    name = serializers.CharField(source="item.name")
    price_cents = serializers.IntegerField(source="item.price_cents")
    price_display = serializers.CharField(source="item.price_display")
    quantity = serializers.IntegerField()
    line_total_cents = serializers.IntegerField()
    line_total_display = serializers.CharField()


class OrderItemSerializer(serializers.ModelSerializer):
    line_total_display = serializers.CharField(read_only=True)

    class Meta:
        model = OrderItem
        fields = ["id", "name", "unit_price_cents", "quantity", "line_total_cents", "line_total_display"]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    total_display = serializers.CharField(read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "status",
            "currency",
            "subtotal_cents",
            "total_cents",
            "total_display",
            "customer_name",
            "customer_email",
            "created_at",
            "items",
        ]


# ---------------------------------------------------------------------------
# Menu
# ---------------------------------------------------------------------------


@api_view(["GET"])
def api_menu_list(request):
    items = MenuItem.objects.filter(is_active=True).order_by("name")
    return Response(MenuItemSerializer(items, many=True).data)


@api_view(["GET"])
def api_menu_detail(request, item_id: int):
    item = MenuItem.objects.filter(id=item_id, is_active=True).first()
    if not item:
        return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
    return Response(MenuItemSerializer(item).data)


# ---------------------------------------------------------------------------
# Reservations
# ---------------------------------------------------------------------------


@api_view(["POST"])
def api_reservation_create(request):
    serializer = ReservationSerializer(data=request.data)
    if serializer.is_valid():
        reservation = serializer.save()
        return Response(ReservationSerializer(reservation).data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ---------------------------------------------------------------------------
# Cart
# ---------------------------------------------------------------------------


@api_view(["GET"])
def api_cart(request):
    lines, subtotal_cents = build_lines(request.session)
    return Response(
        {
            "lines": CartLineSerializer(lines, many=True).data,
            "subtotal_cents": subtotal_cents,
            "subtotal_display": f"${subtotal_cents / 100:.2f}",
        }
    )


@api_view(["POST"])
def api_cart_add(request, item_id: int):
    item = MenuItem.objects.filter(id=item_id, is_active=True).first()
    if not item:
        return Response({"detail": "Item not found or unavailable."}, status=status.HTTP_404_NOT_FOUND)

    try:
        qty = int(request.data.get("qty", 1))
    except (TypeError, ValueError):
        qty = 1
    qty = max(1, min(qty, 50))

    add_item(request.session, item_id=item.id, qty=qty)

    lines, subtotal_cents = build_lines(request.session)
    return Response(
        {
            "detail": f"Added {qty} x {item.name} to cart.",
            "cart": {
                "lines": CartLineSerializer(lines, many=True).data,
                "subtotal_cents": subtotal_cents,
                "subtotal_display": f"${subtotal_cents / 100:.2f}",
            },
        }
    )


@api_view(["POST"])
def api_cart_remove(request, item_id: int):
    remove_item(request.session, item_id=item_id)
    lines, subtotal_cents = build_lines(request.session)
    return Response(
        {
            "detail": "Item removed from cart.",
            "cart": {
                "lines": CartLineSerializer(lines, many=True).data,
                "subtotal_cents": subtotal_cents,
                "subtotal_display": f"${subtotal_cents / 100:.2f}",
            },
        }
    )


@api_view(["POST"])
def api_cart_clear(request):
    clear_cart(request.session)
    return Response({"detail": "Cart cleared."})


# ---------------------------------------------------------------------------
# Checkout
# ---------------------------------------------------------------------------


class CheckoutSerializer(serializers.Serializer):
    customer_name = serializers.CharField(max_length=200)
    customer_email = serializers.EmailField()
    card_number = serializers.CharField(min_length=16, max_length=16)


@api_view(["POST"])
def api_checkout(request):
    lines, subtotal_cents = build_lines(request.session)
    if not lines:
        return Response({"detail": "Your cart is empty."}, status=status.HTTP_400_BAD_REQUEST)

    serializer = CheckoutSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    data = serializer.validated_data
    card_number = data["card_number"]
    last4 = card_number[-4:]
    total_cents = subtotal_cents

    order = Order.objects.create(
        status=Order.STATUS_PENDING,
        subtotal_cents=subtotal_cents,
        total_cents=total_cents,
        currency="USD",
        customer_name=data["customer_name"],
        customer_email=data["customer_email"],
    )

    OrderItem.objects.bulk_create(
        [
            OrderItem(
                order=order,
                menu_item=line.item,
                name=line.item.name,
                unit_price_cents=line.item.price_cents,
                quantity=line.quantity,
                line_total_cents=line.line_total_cents,
            )
            for line in lines
        ]
    )

    # Dummy gateway rules:
    #   4242424242424242 => success
    #   4000000000000002 => insufficient funds
    #   anything else    => generic decline
    if card_number == "4242424242424242":
        PaymentAttempt.objects.create(
            order=order,
            status=PaymentAttempt.STATUS_SUCCEEDED,
            amount_cents=total_cents,
            currency="USD",
            card_last4=last4,
        )
        order.status = Order.STATUS_PAID
        order.save(update_fields=["status"])
        clear_cart(request.session)
        return Response({"detail": "Payment successful.", "order": OrderSerializer(order).data}, status=status.HTTP_201_CREATED)

    failure_reason = "Card declined (dummy)."
    if card_number == "4000000000000002":
        failure_reason = "Insufficient funds (dummy)."

    PaymentAttempt.objects.create(
        order=order,
        status=PaymentAttempt.STATUS_FAILED,
        amount_cents=total_cents,
        currency="USD",
        card_last4=last4,
        failure_reason=failure_reason,
    )
    order.status = Order.STATUS_FAILED
    order.save(update_fields=["status"])
    return Response({"detail": failure_reason}, status=status.HTTP_402_PAYMENT_REQUIRED)


# ---------------------------------------------------------------------------
# Order detail
# ---------------------------------------------------------------------------


@api_view(["GET"])
def api_order_detail(request, order_id: int):
    order = Order.objects.prefetch_related("items").filter(id=order_id).first()
    if not order:
        return Response({"detail": "Order not found."}, status=status.HTTP_404_NOT_FOUND)
    return Response(OrderSerializer(order).data)


# ---------------------------------------------------------------------------
# Newsletter
# ---------------------------------------------------------------------------


class NewsletterSerializer(serializers.Serializer):
    email_address = serializers.EmailField()


@api_view(["POST"])
def api_newsletter_subscribe(request):
    serializer = NewsletterSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    email = serializer.validated_data["email_address"].strip().lower()
    obj, created = NewsletterSubscriber.objects.get_or_create(email_address=email)
    if not created and not obj.is_active:
        obj.is_active = True
        obj.save(update_fields=["is_active"])

    return Response({"detail": "Subscribed successfully."}, status=status.HTTP_200_OK)
