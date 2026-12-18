from decimal import Decimal

from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import BookingForm, BookingLookupForm
from .models import Booking, Movie, Seat, Show, Theatre


def home(request):
    query = request.GET.get("q", "").strip()
    movies = Movie.objects.filter(is_available=True)
    if query:
        movies = movies.filter(
            Q(title__icontains=query)
            | Q(genre__icontains=query)
            | Q(language__icontains=query)
        )
    return render(request, "bookings/home.html", {"movies": movies, "query": query})


def movie_detail(request, slug):
    movie = get_object_or_404(Movie, slug=slug, is_available=True)
    return render(request, "bookings/movie_detail.html", {"movie": movie})


def theatre_list(request, slug):
    movie = get_object_or_404(Movie, slug=slug, is_available=True)
    theatres = (
        Theatre.objects.filter(is_active=True, shows__movie=movie,
                               shows__is_active=True,
                               shows__starts_at__gt=timezone.now())
        .distinct()
    )
    return render(
        request, "bookings/theatre_list.html", {"movie": movie, "theatres": theatres}
    )


def show_list(request, slug, theatre_id):
    movie = get_object_or_404(Movie, slug=slug, is_available=True)
    theatre = get_object_or_404(Theatre, pk=theatre_id, is_active=True)
    shows = Show.objects.filter(
        movie=movie,
        theatre=theatre,
        is_active=True,
        starts_at__gt=timezone.now(),
    ).order_by("starts_at")
    return render(
        request,
        "bookings/show_list.html",
        {"movie": movie, "theatre": theatre, "shows": shows},
    )


def seat_selection(request, show_id):
    show = get_object_or_404(
        Show.objects.select_related("movie", "theatre"),
        pk=show_id,
        is_active=True,
        starts_at__gt=timezone.now(),
        movie__is_available=True,
        theatre__is_active=True,
    )
    seats = show.seats.all()
    if request.method == "POST":
        form = BookingForm(request.POST, show=show)
        if form.is_valid():
            try:
                with transaction.atomic():
                    selected_ids = [seat.pk for seat in form.cleaned_data["seats"]]
                    locked_seats = list(
                        Seat.objects.select_for_update()
                        .filter(show=show, pk__in=selected_ids)
                        .order_by("pk")
                    )
                    if len(locked_seats) != len(set(selected_ids)) or any(
                        seat.status != Seat.Status.AVAILABLE or seat.booking_id
                        for seat in locked_seats
                    ):
                        raise ValueError(
                            "One or more selected seats were just booked. Please choose again."
                        )
                    total = show.ticket_price * len(locked_seats)
                    booking = Booking.objects.create(
                        show=show,
                        customer_name=form.cleaned_data["customer_name"],
                        customer_email=form.cleaned_data["customer_email"],
                        customer_phone=form.cleaned_data["customer_phone"],
                        total_amount=total.quantize(Decimal("0.01")),
                    )
                    Seat.objects.filter(pk__in=selected_ids).update(
                        status=Seat.Status.BOOKED, booking=booking
                    )
            except ValueError as exc:
                form.add_error(None, str(exc))
            else:
                messages.success(request, "Your seats have been booked.")
                return redirect("booking_confirmation", booking_id=booking.booking_id)
    else:
        form = BookingForm(show=show)
    return render(
        request,
        "bookings/seat_selection.html",
        {
            "show": show,
            "seats": seats,
            "form": form,
            "selected_seat_ids": request.POST.getlist("seats"),
        },
    )


def booking_confirmation(request, booking_id):
    booking = get_object_or_404(
        Booking.objects.select_related("show__movie", "show__theatre").prefetch_related(
            "seats"
        ),
        booking_id=booking_id,
    )
    return render(request, "bookings/confirmation.html", {"booking": booking})


def my_bookings(request):
    form = BookingLookupForm(request.GET or None)
    booking = None
    if request.GET and form.is_valid():
        booking = Booking.objects.filter(
            booking_id=form.cleaned_data["booking_id"],
            customer_email__iexact=form.cleaned_data["customer_email"],
        ).first()
        if booking is None:
            messages.error(request, "No booking matched that reference and email.")
    return render(
        request, "bookings/my_bookings.html", {"form": form, "booking": booking}
    )


@staff_member_required
def admin_dashboard(request):
    recent_bookings = Booking.objects.select_related(
        "show__movie", "show__theatre"
    )[:10]
    context = {
        "movie_count": Movie.objects.count(),
        "theatre_count": Theatre.objects.count(),
        "show_count": Show.objects.filter(is_active=True).count(),
        "booking_count": Booking.objects.count(),
        "recent_bookings": recent_bookings,
    }
    return render(request, "bookings/admin_dashboard.html", context)
