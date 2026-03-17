from __future__ import annotations

from dataclasses import dataclass

from .models import MenuItem


CART_SESSION_KEY = "cart"


def get_cart(session) -> dict[str, int]:
    cart = session.get(CART_SESSION_KEY)
    if not isinstance(cart, dict):
        cart = {}
        session[CART_SESSION_KEY] = cart
    # Normalize values to ints >= 0.
    normalized: dict[str, int] = {}
    for k, v in cart.items():
        try:
            qty = int(v)
        except (TypeError, ValueError):
            continue
        if qty > 0:
            normalized[str(k)] = qty
    if normalized != cart:
        session[CART_SESSION_KEY] = normalized
    return session[CART_SESSION_KEY]


def cart_count(session) -> int:
    cart = get_cart(session)
    return sum(int(qty) for qty in cart.values())


def add_item(session, *, item_id: int, qty: int = 1) -> int:
    cart = get_cart(session)
    key = str(item_id)
    cart[key] = int(cart.get(key, 0)) + int(qty)
    if cart[key] <= 0:
        cart.pop(key, None)
    session.modified = True
    return cart.get(key, 0)


def remove_item(session, *, item_id: int) -> None:
    cart = get_cart(session)
    cart.pop(str(item_id), None)
    session.modified = True


def clear(session) -> None:
    session[CART_SESSION_KEY] = {}
    session.modified = True


@dataclass(frozen=True)
class CartLine:
    item: MenuItem
    quantity: int
    line_total_cents: int

    @property
    def line_total_display(self) -> str:
        return f"${self.line_total_cents / 100:.2f}"


def build_lines(session) -> tuple[list[CartLine], int]:
    cart = get_cart(session)
    if not cart:
        return ([], 0)

    ids = []
    for k in cart.keys():
        try:
            ids.append(int(k))
        except ValueError:
            continue

    items = {m.id: m for m in MenuItem.objects.filter(id__in=ids, is_active=True)}
    lines: list[CartLine] = []
    subtotal = 0

    for item_id in ids:
        item = items.get(item_id)
        if not item:
            continue
        qty = int(cart.get(str(item_id), 0))
        if qty <= 0:
            continue
        line_total = item.price_cents * qty
        subtotal += line_total
        lines.append(CartLine(item=item, quantity=qty, line_total_cents=line_total))

    return (lines, subtotal)
