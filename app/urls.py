from django.urls import path
from django.contrib.auth import views as auth_views
from rest_framework.authtoken import views as token_views
from .views import ClassListView, BookingCreateView, BookingListView

urlpatterns = [
    path("classes", ClassListView.as_view(), name="list-classes"),
    path("book", BookingCreateView.as_view(), name="book-class"),
    path("bookings", BookingListView.as_view(), name="list-bookings"),
    path("token", token_views.obtain_auth_token, name="obtain-token"),
]