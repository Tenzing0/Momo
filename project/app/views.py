from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .forms import DummyPaymentForm, NewsletterForm, ReservationForm
from .models import MenuItem, NewsletterSubscriber, Order, OrderItem, PaymentAttempt
from .cart import add_item, build_lines, clear as clear_cart, remove_item


def home(request):
    featured_items = list(MenuItem.objects.filter(is_active=True).order_by("name")[:6])
    return render(request, "home.html", {"featured_items": featured_items})


def reservations(request):
    if request.method == "POST":
        form = ReservationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Reservation received. We will confirm shortly.")
            return redirect("reservations")
    else:
        form = ReservationForm()

    return render(request, "reservations.html", {"form": form})


def about(request):
    return render(request, "about.html")


def menu(request):
    items = MenuItem.objects.filter(is_active=True).order_by("name")
    return render(request, "menu.html", {"items": items})


@require_POST
def newsletter_subscribe(request):
    form = NewsletterForm(request.POST)
    if form.is_valid():
        email = form.cleaned_data["email_address"].strip().lower()
        obj, created = NewsletterSubscriber.objects.get_or_create(email_address=email)
        if not created and not obj.is_active:
            obj.is_active = True
            obj.save(update_fields=["is_active"])

        messages.success(request, "Thanks for subscribing.")
    else:
        messages.error(request, "Please enter a valid email address.")

    return redirect(request.META.get("HTTP_REFERER") or "home")


def cart(request):
    lines, subtotal_cents = build_lines(request.session)
    return render(
        request,
        "cart.html",
        {
            "lines": lines,
            "subtotal_cents": subtotal_cents,
            "subtotal_display": f"${subtotal_cents / 100:.2f}",
        },
    )


@require_POST
def cart_add(request, item_id: int):
    item = MenuItem.objects.filter(id=item_id, is_active=True).first()
    if not item:
        messages.error(request, "That item is not available.")
        return redirect(request.META.get("HTTP_REFERER") or "menu")

    qty_raw = request.POST.get("qty", "1")
    try:
        qty = int(qty_raw)
    except ValueError:
        qty = 1
    qty = max(1, min(qty, 50))

    add_item(request.session, item_id=item.id, qty=qty)
    messages.success(request, f"Added {qty} x {item.name} to cart.")
    return redirect(request.META.get("HTTP_REFERER") or "menu")


@require_POST
def cart_remove(request, item_id: int):
    remove_item(request.session, item_id=item_id)
    messages.success(request, "Removed item from cart.")
    return redirect("cart")


@require_POST
def cart_decrease(request, item_id: int):
    # Decrement by 1; if it reaches 0 it will be removed.
    add_item(request.session, item_id=item_id, qty=-1)
    return redirect("cart")


@require_POST
def cart_clear(request):
    clear_cart(request.session)
    messages.success(request, "Cart cleared.")
    return redirect("cart")


def checkout(request):
    lines, subtotal_cents = build_lines(request.session)
    if not lines:
        messages.error(request, "Your cart is empty.")
        return redirect("menu")

    total_cents = subtotal_cents  # no taxes/shipping in the dummy flow

    if request.method == "POST":
        form = DummyPaymentForm(request.POST)
        if form.is_valid():
            card_number = form.cleaned_data["card_number"]
            last4 = card_number[-4:]

            order = Order.objects.create(
                status=Order.STATUS_PENDING,
                subtotal_cents=subtotal_cents,
                total_cents=total_cents,
                currency="USD",
                customer_name=form.cleaned_data["customer_name"],
                customer_email=form.cleaned_data["customer_email"],
            )

            items = []
            for line in lines:
                items.append(
                    OrderItem(
                        order=order,
                        menu_item=line.item,
                        name=line.item.name,
                        unit_price_cents=line.item.price_cents,
                        quantity=line.quantity,
                        line_total_cents=line.line_total_cents,
                    )
                )
            OrderItem.objects.bulk_create(items)

            # Dummy "gateway" rules:
            # - 4242 4242 4242 4242 => success
            # - 4000 0000 0000 0002 => failure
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
                # Always clear cart on successful payment.
                clear_cart(request.session)
                messages.success(request, "Payment successful.")
                return redirect("order_confirmation", order_id=order.id)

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
            messages.error(request, failure_reason)
            return redirect("checkout")
    else:
        form = DummyPaymentForm()

    return render(
        request,
        "checkout.html",
        {
            "lines": lines,
            "subtotal_display": f"${subtotal_cents / 100:.2f}",
            "total_display": f"${total_cents / 100:.2f}",
            "form": form,
        },
    )


def order_confirmation(request, order_id: int):
    order = Order.objects.prefetch_related("items").filter(id=order_id).first()
    if not order:
        messages.error(request, "Order not found.")
        return redirect("home")
    return render(request, "order_confirmation.html", {"order": order})
