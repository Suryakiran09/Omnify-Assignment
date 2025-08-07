from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from .models import Instructor, GameType, GameSession, Booking

class FitnessStudioAPITestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='password123'
        )
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.token.key}')
        
        self.instructor = Instructor.objects.create(name="Test Instructor")
        self.game_type = GameType.objects.create(fitness_class="YOGA")
        self.session = GameSession.objects.create(
            game_type=self.game_type,
            instructor=self.instructor,
            start_time=timezone.now() + timedelta(hours=2),
            end_time=timezone.now() + timedelta(hours=3),
            available_slots=10
        )

    def test_get_classes(self):
        url = reverse('list-classes')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['game_type']['fitness_class'], 'YOGA')

    def test_book_class_success(self):
        url = reverse('book-class')
        data = {
            'class_id': self.session.id,
            'client_name': 'John Doe'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['message'], 'Booking successful')
        
        self.session.refresh_from_db()
        self.assertEqual(self.session.available_slots, 9)

    def test_book_class_no_slots(self):
        self.session.available_slots = 0
        self.session.save()
        
        url = reverse('book-class')
        data = {
            'class_id': self.session.id,
            'client_name': 'John Doe'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_book_class_duplicate_booking(self):
        Booking.objects.create(
            session=self.session,
            user=self.user,
            client_name='John Doe'
        )
        
        url = reverse('book-class')
        data = {
            'class_id': self.session.id,
            'client_name': 'John Doe'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_book_class_past_session(self):
        past_session = GameSession.objects.create(
            game_type=self.game_type,
            instructor=self.instructor,
            start_time=timezone.now() - timedelta(hours=2),
            end_time=timezone.now() - timedelta(hours=1),
            available_slots=5
        )
        
        url = reverse('book-class')
        data = {
            'class_id': past_session.id,
            'client_name': 'John Doe'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_get_bookings_authenticated(self):
        booking = Booking.objects.create(
            session=self.session,
            user=self.user,
            client_name='John Doe'
        )
        
        url = reverse('list-bookings')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['user_email'], 'test@example.com')

    def test_book_class_unauthenticated(self):
        self.client.credentials()
        url = reverse('book-class')
        data = {
            'class_id': self.session.id,
            'client_name': 'John Doe'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_get_bookings_unauthenticated(self):
        self.client.credentials()
        url = reverse('list-bookings')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

class ModelTestCase(TestCase):
    def test_instructor_creation(self):
        instructor = Instructor.objects.create(name="Test Instructor")
        self.assertEqual(instructor.name, "Test Instructor")

    def test_game_type_creation(self):
        game_type = GameType.objects.create(fitness_class="ZUMBA")
        self.assertEqual(game_type.fitness_class, "ZUMBA")

    def test_game_session_creation(self):
        instructor = Instructor.objects.create(name="Test Instructor")
        game_type = GameType.objects.create(fitness_class="HIIT")
        session = GameSession.objects.create(
            game_type=game_type,
            instructor=instructor,
            start_time=timezone.now() + timedelta(hours=1),
            end_time=timezone.now() + timedelta(hours=2),
            available_slots=15
        )
        self.assertEqual(session.available_slots, 15)
        self.assertFalse(session.is_booked)

    def test_booking_creation(self):
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='password123'
        )
        instructor = Instructor.objects.create(name="Test Instructor")
        game_type = GameType.objects.create(fitness_class="YOGA")
        session = GameSession.objects.create(
            game_type=game_type,
            instructor=instructor,
            start_time=timezone.now() + timedelta(hours=1),
            end_time=timezone.now() + timedelta(hours=2),
            available_slots=10
        )
        booking = Booking.objects.create(
            session=session,
            user=user,
            client_name="John Doe"
        )
        self.assertEqual(booking.client_name, "John Doe")
        self.assertEqual(booking.user, user)
