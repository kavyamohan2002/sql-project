from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Booking, Movie, Seat, Show, Theatre


class BookingFlowTests(TestCase):
    def setUp(self):
        self.movie = Movie.objects.create(
            title="Test Feature",
            genre="Drama",
            language="English",
            duration_minutes=100,
            release_date=timezone.localdate(),
            description="A fictional test movie.",
        )
        self.theatre = Theatre.objects.create(name="Test Cinema", location="Central")
        self.show = Show.objects.create(
            movie=self.movie,
            theatre=self.theatre,
            starts_at=timezone.now() + timedelta(days=1),
            ticket_price=Decimal("275.00"),
        )
        self.seat_one = Seat.objects.create(
            show=self.show, row_label="A", seat_number=1
        )
        self.seat_two = Seat.objects.create(
            show=self.show, row_label="A", seat_number=2
        )
        self.booking_url = reverse("seat_selection", args=[self.show.pk])

    def booking_data(self, *seat_ids):
        return {
            "customer_name": "Alex Customer",
            "customer_email": "alex@example.com",
            "customer_phone": "+1 555 123 4567",
            "ticket_price": "0.01",
            "seats": [str(seat_id) for seat_id in seat_ids],
        }

    def test_new_shows_default_to_two_hundred_rupees_per_ticket(self):
        show = Show.objects.create(
            movie=self.movie,
            theatre=self.theatre,
            starts_at=timezone.now() + timedelta(days=2),
        )

        self.assertEqual(show.ticket_price, Decimal("200.00"))

    def test_booking_uses_database_price_and_marks_selected_seats(self):
        response = self.client.post(
            self.booking_url,
            self.booking_data(self.seat_one.pk, self.seat_two.pk),
            follow=True,
        )

        booking = Booking.objects.get()
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "bookings/confirmation.html")
        self.assertContains(response, str(booking.booking_id))
        self.assertEqual(booking.total_amount, Decimal("550.00"))
        self.assertEqual(booking.seats.count(), 2)
        self.assertTrue(
            all(
                seat.status == Seat.Status.BOOKED and seat.booking_id == booking.pk
                for seat in booking.seats.all()
            )
        )

    def test_already_booked_seat_cannot_be_booked_again(self):
        self.client.post(self.booking_url, self.booking_data(self.seat_one.pk))
        response = self.client.post(
            self.booking_url, self.booking_data(self.seat_one.pk)
        )

        self.assertEqual(Booking.objects.count(), 1)
        booking = Booking.objects.get()
        self.assertEqual(
            Seat.objects.get(pk=self.seat_one.pk).booking_id, booking.pk
        )
        self.assertContains(response, "Select a valid choice")

    def test_booking_lookup_requires_reference_and_matching_email(self):
        self.client.post(self.booking_url, self.booking_data(self.seat_one.pk))
        booking = Booking.objects.get()
        lookup_url = reverse("my_bookings")

        response = self.client.get(
            lookup_url,
            {
                "booking_id": str(booking.booking_id),
                "customer_email": "alex@example.com",
            },
        )
        self.assertContains(response, "Test Feature")

        response = self.client.get(
            lookup_url,
            {
                "booking_id": str(booking.booking_id),
                "customer_email": "other@example.com",
            },
        )
        self.assertContains(response, "No booking matched")

    def test_staff_dashboard_requires_staff_access(self):
        response = self.client.get(reverse("admin_dashboard"))

        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)
