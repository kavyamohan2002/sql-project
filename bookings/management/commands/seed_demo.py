from datetime import datetime, time, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from bookings.models import Movie, Seat, Show, Theatre


class Command(BaseCommand):
    help = "Create sample movies, theatres, upcoming shows, and seats."

    def handle(self, *args, **options):
        movies_data = [
            {
                "title": "Midnight Signal",
                "genre": "Mystery / Thriller",
                "language": "English",
                "duration_minutes": 124,
                "description": "A late-night radio host follows a mysterious signal across the city and uncovers a secret hiding in plain sight.",
            },
            {
                "title": "Monsoon Memories",
                "genre": "Drama / Romance",
                "language": "Hindi",
                "duration_minutes": 138,
                "description": "Two old friends reconnect in their hometown and discover that some promises are worth keeping.",
            },
            {
                "title": "Orbit of Tomorrow",
                "genre": "Science Fiction / Adventure",
                "language": "English",
                "duration_minutes": 116,
                "description": "A resourceful crew races to bring a stranded research station safely back to Earth.",
            },
        ]
        movies = []
        for item in movies_data:
            movie, _ = Movie.objects.update_or_create(
                title=item["title"],
                defaults={
                    **item,
                    "release_date": timezone.localdate() - timedelta(days=14),
                    "is_available": True,
                },
            )
            movies.append(movie)

        theatres_data = [
            ("Crescent Cinemas", "Downtown", "12 Market Street"),
            ("Starlight Multiplex", "Riverside", "8 River Avenue"),
            ("Grand Screen", "Uptown", "45 Central Road"),
        ]
        theatres = []
        for name, location, address in theatres_data:
            theatre, _ = Theatre.objects.update_or_create(
                name=name,
                defaults={"location": location, "address": address, "is_active": True},
            )
            theatres.append(theatre)

        show_count = 0
        for movie in movies:
            for theatre in theatres:
                for day_offset, show_time in enumerate(
                    (time(14, 0), time(18, 0), time(21, 0))
                ):
                    show_date = timezone.localdate() + timedelta(days=day_offset + 1)
                    starts_at = timezone.make_aware(
                        datetime.combine(show_date, show_time),
                        timezone.get_current_timezone(),
                    )
                    show, _ = Show.objects.update_or_create(
                        movie=movie,
                        theatre=theatre,
                        starts_at=starts_at,
                        defaults={
                            "ticket_price": Decimal("200.00"),
                            "is_active": True,
                        },
                    )
                    for row in "ABCDE":
                        for seat_number in range(1, 9):
                            Seat.objects.get_or_create(
                                show=show,
                                row_label=row,
                                seat_number=seat_number,
                            )
                    show_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Demo data ready: {len(movies)} movies, "
                f"{len(theatres)} theatres, {show_count} shows, 40 seats per show."
            )
        )
