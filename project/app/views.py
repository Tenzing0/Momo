from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .forms import NewsletterForm, ReservationForm
from .models import MenuItem, NewsletterSubscriber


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
