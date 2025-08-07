from django.db import models
from django.contrib.auth.models import User

class Instructor(models.Model):
    name = models.CharField(max_length=30)

class GameType(models.Model):
    FITNESS_CHOICES = [
        ("YOGA", "Yoga"),
        ("ZUMBA", "Zumba"),
        ("HIIT", "HIIT")
    ]
    fitness_class = models.CharField(max_length=30, choices=FITNESS_CHOICES)

class GameSession(models.Model):
    game_type = models.ForeignKey(GameType, on_delete=models.CASCADE, related_name="sessions")
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    instructor = models.ForeignKey(Instructor, on_delete=models.CASCADE, related_name="sessions")
    available_slots = models.IntegerField(default=10)
    is_booked = models.BooleanField(default=False)

class Booking(models.Model):
    session = models.ForeignKey(GameSession, on_delete=models.CASCADE, related_name="bookings")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="bookings")
    client_name = models.CharField(max_length=100)