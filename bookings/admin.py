from django.contrib import admin

from .models import Booking, Movie, Seat, Show, Theatre


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ("title", "genre", "language", "release_date", "is_available")
    list_filter = ("is_available", "language", "genre")
    search_fields = ("title", "genre", "language")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(Theatre)
class TheatreAdmin(admin.ModelAdmin):
    list_display = ("name", "location", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "location")


class SeatInline(admin.TabularInline):
    model = Seat
    extra = 0
    fields = ("row_label", "seat_number", "status", "booking")
    readonly_fields = ("booking",)


@admin.register(Show)
class ShowAdmin(admin.ModelAdmin):
    list_display = ("movie", "theatre", "starts_at", "ticket_price", "is_active")
    list_filter = ("is_active", "theatre")
    search_fields = ("movie__title", "theatre__name")
    inlines = [SeatInline]


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        "booking_id",
        "customer_name",
        "customer_email",
        "show",
        "total_amount",
        "created_at",
    )
    list_filter = ("created_at", "show__theatre")
    search_fields = ("booking_id", "customer_name", "customer_email")
    readonly_fields = (
        "booking_id",
        "show",
        "customer_name",
        "customer_email",
        "customer_phone",
        "total_amount",
        "created_at",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
