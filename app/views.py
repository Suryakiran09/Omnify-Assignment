from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.permissions import AllowAny
from django.utils.timezone import now
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User
import logging

from .models import GameSession, Booking
from .serializers import (
    GameSessionSerializer,
    BookingCreateSerializer,
    BookingViewSerializer
)

logger = logging.getLogger(__name__)

class ClassListView(generics.ListAPIView):
    serializer_class = GameSessionSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return GameSession.objects.filter(
            start_time__gte=now(),
            available_slots__gt=0
        ).select_related('game_type', 'instructor')

class BookingCreateView(generics.CreateAPIView):
    serializer_class = BookingCreateSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        class_id = serializer.validated_data['class_id']
        client_name = serializer.validated_data['client_name']
        
        try:
            with transaction.atomic():
                session = get_object_or_404(GameSession, id=class_id)
                
                if session.start_time <= now():
                    raise ValidationError({"error": "Cannot book a class that has already started"})
                
                if session.available_slots <= 0:
                    raise ValidationError({"error": "No available slots for this class"})
                
                existing_booking = Booking.objects.filter(
                    session=session,
                    user=request.user
                ).first()
                
                if existing_booking:
                    raise ValidationError({"error": "You have already booked this class"})
                
                booking = Booking.objects.create(
                    session=session,
                    user=request.user,
                    client_name=client_name
                )
                
                session.available_slots -= 1
                session.save()
                
                logger.info(f"Booking created: {booking.id} for class {session.id} by {request.user.email}")
                
                return Response({
                    "message": "Booking successful",
                    "booking_id": booking.id,
                    "class_name": session.game_type.fitness_class,
                    "instructor": session.instructor.name,
                    "start_time": session.start_time,
                    "available_slots_remaining": session.available_slots
                }, status=status.HTTP_201_CREATED)
                
        except ValidationError:
            raise
        except Exception as e:
            logger.error(f"Booking error: {str(e)}")
            raise ValidationError({"error": "An error occurred while processing your booking"})

class BookingListView(generics.ListAPIView):
    serializer_class = BookingViewSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user).select_related('session__game_type', 'session__instructor')