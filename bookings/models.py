import uuid
from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone
from django.utils.text import slugify


class Movie(models.Model):
    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    genre = models.CharField(max_length=100)
    language = models.CharField(max_length=60)
    duration_minutes = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1)]
    )
    release_date = models.DateField()
    description = models.TextField()
    poster_url = models.URLField(blank=True)
    is_available = models.BooleanField(default=True)

    class Meta:
        ordering = ["title"]
        db_table = "movies"

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            self.slug = base_slug
            suffix = 2
            while Movie.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
                self.slug = f"{base_slug}-{suffix}"
                suffix += 1
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class Theatre(models.Model):
    name = models.CharField(max_length=150)
    location = models.CharField(max_length=200)
    address = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        db_table = "theatres"

    def __str__(self):
        return f"{self.name} - {self.location}"


class Show(models.Model):
    movie = models.ForeignKey(
        Movie, on_delete=models.CASCADE, related_name="shows"
    )
    theatre = models.ForeignKey(
        Theatre, on_delete=models.CASCADE, related_name="shows"
    )
    starts_at = models.DateTimeField()
    ticket_price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=Decimal("200.00"),
        validators=[MinValueValidator(0)],
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["starts_at"]
        db_table = "shows"
        indexes = [models.Index(fields=["movie", "theatre", "starts_at"])]

    def __str__(self):
        return f"{self.movie} at {self.theatre} on {self.starts_at:%d %b, %I:%M %p}"

    @property
    def available_seat_count(self):
        return self.seats.filter(status=Seat.Status.AVAILABLE).count()


class Booking(models.Model):
    booking_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    show = models.ForeignKey(
        Show, on_delete=models.PROTECT, related_name="bookings"
    )
    customer_name = models.CharField(max_length=120)
    customer_email = models.EmailField()
    customer_phone = models.CharField(max_length=20)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]
        db_table = "bookings"

    def __str__(self):
        return f"{self.booking_id} - {self.customer_name}"

    @property
    def seat_list(self):
        return ", ".join(str(seat) for seat in self.seats.all())


class Seat(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = "available", "Available"
        BOOKED = "booked", "Booked"

    show = models.ForeignKey(Show, on_delete=models.CASCADE, related_name="seats")
    row_label = models.CharField(max_length=3)
    seat_number = models.PositiveSmallIntegerField()
    status = models.CharField(
        max_length=12, choices=Status.choices, default=Status.AVAILABLE
    )
    booking = models.ForeignKey(
        Booking,
        on_delete=models.SET_NULL,
        related_name="seats",
        blank=True,
        null=True,
    )

    class Meta:
        ordering = ["row_label", "seat_number"]
        db_table = "seats"
        constraints = [
            models.UniqueConstraint(
                fields=["show", "row_label", "seat_number"],
                name="unique_seat_position_per_show",
            )
        ]

    def __str__(self):
        return f"{self.row_label}{self.seat_number}"
