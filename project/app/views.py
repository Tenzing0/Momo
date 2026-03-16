from django.http import HttpResponse


def home(request):
    return HttpResponse("Hello world: Home")


def reservations(request):
    return HttpResponse("Hello world: Reservations")


def about(request):
    return HttpResponse("Hello world: About")


def menu(request):
    return HttpResponse("Hello world: Menu")
