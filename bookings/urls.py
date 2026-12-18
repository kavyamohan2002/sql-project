from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("movies/<slug:slug>/", views.movie_detail, name="movie_detail"),
    path("movies/<slug:slug>/theatres/", views.theatre_list, name="theatre_list"),
    path(
        "movies/<slug:slug>/theatres/<int:theatre_id>/shows/",
        views.show_list,
        name="show_list",
    ),
    path("shows/<int:show_id>/seats/", views.seat_selection, name="seat_selection"),
    path("bookings/confirmation/<uuid:booking_id>/", views.booking_confirmation, name="booking_confirmation"),
    path("my-bookings/", views.my_bookings, name="my_bookings"),
    path("login/", auth_views.LoginView.as_view(template_name="bookings/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("manage/", views.admin_dashboard, name="admin_dashboard"),
]
