from django.test import TestCase
from rest_framework.test import APIClient

from .models import MenuItem, NewsletterSubscriber, Order, PaymentAttempt, Reservation


def make_item(**kwargs) -> MenuItem:
    defaults = dict(name="Test Dumpling", description="Yummy", price_cents=1000, currency="USD")
    defaults.update(kwargs)
    return MenuItem.objects.create(**defaults)


class ApiReservationCreateTest(TestCase):
    url = "/api/reservations/"

    def setUp(self):
        self.client = APIClient()

    def test_creates_reservation(self):
        payload = {
            "full_name": "Jane Doe",
            "email_address": "jane@example.com",
            "phone_number": "555-1234",
            "number_of_guests": 4,
            "date": "2026-05-01",
            "preferred_time": "19:00",
            "special_request": "Window seat",
        }
        resp = self.client.post(self.url, payload, format="json")
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(Reservation.objects.count(), 1)
        r = Reservation.objects.first()
        self.assertEqual(r.full_name, "Jane Doe")
        self.assertEqual(r.number_of_guests, 4)

    def test_missing_required_fields_returns_400(self):
        resp = self.client.post(self.url, {}, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("full_name", resp.data)

    def test_invalid_email_returns_400(self):
        payload = {
            "full_name": "Jane",
            "email_address": "not-an-email",
            "phone_number": "555",
            "number_of_guests": 2,
            "date": "2026-05-01",
            "preferred_time": "18:00",
        }
        resp = self.client.post(self.url, payload, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("email_address", resp.data)


class ApiCartAddTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.item = make_item()

    def test_adds_item_to_cart(self):
        resp = self.client.post(f"/api/cart/add/{self.item.id}/", {"qty": 2}, format="json")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("Added 2 x", resp.data["detail"])
        self.assertEqual(len(resp.data["cart"]["lines"]), 1)
        self.assertEqual(resp.data["cart"]["lines"][0]["quantity"], 2)

    def test_defaults_qty_to_1(self):
        resp = self.client.post(f"/api/cart/add/{self.item.id}/", {}, format="json")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data["cart"]["lines"][0]["quantity"], 1)

    def test_invalid_item_returns_404(self):
        resp = self.client.post("/api/cart/add/99999/", {"qty": 1}, format="json")
        self.assertEqual(resp.status_code, 404)

    def test_inactive_item_returns_404(self):
        inactive = make_item(name="Gone", is_active=False)
        resp = self.client.post(f"/api/cart/add/{inactive.id}/", {"qty": 1}, format="json")
        self.assertEqual(resp.status_code, 404)

    def test_qty_capped_at_50(self):
        resp = self.client.post(f"/api/cart/add/{self.item.id}/", {"qty": 200}, format="json")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data["cart"]["lines"][0]["quantity"], 50)

    def test_subtotal_correct(self):
        resp = self.client.post(f"/api/cart/add/{self.item.id}/", {"qty": 3}, format="json")
        self.assertEqual(resp.data["cart"]["subtotal_cents"], self.item.price_cents * 3)


class ApiCartRemoveTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.item = make_item()

    def _add(self, qty=1):
        self.client.post(f"/api/cart/add/{self.item.id}/", {"qty": qty}, format="json")

    def test_removes_item(self):
        self._add(2)
        resp = self.client.post(f"/api/cart/remove/{self.item.id}/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data["cart"]["lines"], [])
        self.assertEqual(resp.data["cart"]["subtotal_cents"], 0)

    def test_remove_nonexistent_item_is_noop(self):
        resp = self.client.post("/api/cart/remove/99999/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data["cart"]["lines"], [])


class ApiCartClearTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.item = make_item()

    def test_clears_cart(self):
        self.client.post(f"/api/cart/add/{self.item.id}/", {"qty": 3}, format="json")
        resp = self.client.post("/api/cart/clear/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data["detail"], "Cart cleared.")

        cart_resp = self.client.get("/api/cart/")
        self.assertEqual(cart_resp.data["lines"], [])
        self.assertEqual(cart_resp.data["subtotal_cents"], 0)

    def test_clear_empty_cart_is_ok(self):
        resp = self.client.post("/api/cart/clear/")
        self.assertEqual(resp.status_code, 200)


class ApiCheckoutTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.item = make_item(price_cents=1500)

    def _add_to_cart(self, qty=1):
        self.client.post(f"/api/cart/add/{self.item.id}/", {"qty": qty}, format="json")

    def _checkout(self, card_number, name="Test User", email="test@example.com"):
        return self.client.post(
            "/api/checkout/",
            {"customer_name": name, "customer_email": email, "card_number": card_number},
            format="json",
        )

    # --- success path ---

    def test_successful_payment_returns_201(self):
        self._add_to_cart(2)
        resp = self._checkout("4242424242424242")
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(resp.data["detail"], "Payment successful.")

    def test_successful_payment_creates_paid_order(self):
        self._add_to_cart(2)
        self._checkout("4242424242424242")
        order = Order.objects.first()
        self.assertEqual(order.status, Order.STATUS_PAID)
        self.assertEqual(order.total_cents, self.item.price_cents * 2)

    def test_successful_payment_creates_order_items(self):
        self._add_to_cart(3)
        self._checkout("4242424242424242")
        order = Order.objects.first()
        self.assertEqual(order.items.count(), 1)
        line = order.items.first()
        self.assertEqual(line.quantity, 3)
        self.assertEqual(line.unit_price_cents, self.item.price_cents)

    def test_successful_payment_creates_succeeded_attempt(self):
        self._add_to_cart()
        self._checkout("4242424242424242")
        attempt = PaymentAttempt.objects.first()
        self.assertEqual(attempt.status, PaymentAttempt.STATUS_SUCCEEDED)
        self.assertEqual(attempt.card_last4, "4242")

    def test_successful_payment_clears_cart(self):
        self._add_to_cart(2)
        self._checkout("4242424242424242")
        cart_resp = self.client.get("/api/cart/")
        self.assertEqual(cart_resp.data["lines"], [])

    def test_response_includes_order_data(self):
        self._add_to_cart()
        resp = self._checkout("4242424242424242")
        self.assertIn("order", resp.data)
        self.assertEqual(resp.data["order"]["status"], "paid")
        self.assertEqual(resp.data["order"]["customer_email"], "test@example.com")

    # --- failure path ---

    def test_insufficient_funds_returns_402(self):
        self._add_to_cart()
        resp = self._checkout("4000000000000002")
        self.assertEqual(resp.status_code, 402)
        self.assertIn("Insufficient funds", resp.data["detail"])

    def test_generic_decline_returns_402(self):
        self._add_to_cart()
        resp = self._checkout("1111111111111111")
        self.assertEqual(resp.status_code, 402)
        self.assertIn("declined", resp.data["detail"])

    def test_failed_payment_creates_failed_order(self):
        self._add_to_cart()
        self._checkout("4000000000000002")
        order = Order.objects.first()
        self.assertEqual(order.status, Order.STATUS_FAILED)

    def test_failed_payment_creates_failed_attempt(self):
        self._add_to_cart()
        self._checkout("4000000000000002")
        attempt = PaymentAttempt.objects.first()
        self.assertEqual(attempt.status, PaymentAttempt.STATUS_FAILED)
        self.assertIn("Insufficient funds", attempt.failure_reason)

    def test_failed_payment_does_not_clear_cart(self):
        self._add_to_cart(2)
        self._checkout("4000000000000002")
        cart_resp = self.client.get("/api/cart/")
        self.assertEqual(len(cart_resp.data["lines"]), 1)

    # --- validation ---

    def test_empty_cart_returns_400(self):
        resp = self._checkout("4242424242424242")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("empty", resp.data["detail"])

    def test_missing_fields_returns_400(self):
        self._add_to_cart()
        resp = self.client.post("/api/checkout/", {}, format="json")
        self.assertEqual(resp.status_code, 400)

    def test_invalid_email_returns_400(self):
        self._add_to_cart()
        resp = self._checkout("4242424242424242", email="not-an-email")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("customer_email", resp.data)

    def test_card_number_must_be_16_digits(self):
        self._add_to_cart()
        resp = self._checkout("12345")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("card_number", resp.data)


class ApiNewsletterSubscribeTest(TestCase):
    url = "/api/newsletter/subscribe/"

    def setUp(self):
        self.client = APIClient()

    def test_subscribes_new_email(self):
        resp = self.client.post(self.url, {"email_address": "hello@example.com"}, format="json")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data["detail"], "Subscribed successfully.")
        self.assertEqual(NewsletterSubscriber.objects.count(), 1)

    def test_resubscribes_inactive_subscriber(self):
        sub = NewsletterSubscriber.objects.create(email_address="hello@example.com", is_active=False)
        resp = self.client.post(self.url, {"email_address": "hello@example.com"}, format="json")
        self.assertEqual(resp.status_code, 200)
        sub.refresh_from_db()
        self.assertTrue(sub.is_active)

    def test_duplicate_active_subscription_is_idempotent(self):
        self.client.post(self.url, {"email_address": "hello@example.com"}, format="json")
        resp = self.client.post(self.url, {"email_address": "hello@example.com"}, format="json")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(NewsletterSubscriber.objects.count(), 1)

    def test_email_normalised_to_lowercase(self):
        self.client.post(self.url, {"email_address": "Hello@Example.COM"}, format="json")
        self.assertTrue(NewsletterSubscriber.objects.filter(email_address="hello@example.com").exists())

    def test_invalid_email_returns_400(self):
        resp = self.client.post(self.url, {"email_address": "not-an-email"}, format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("email_address", resp.data)

    def test_missing_email_returns_400(self):
        resp = self.client.post(self.url, {}, format="json")
        self.assertEqual(resp.status_code, 400)
