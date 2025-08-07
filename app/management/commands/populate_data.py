from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from app.models import Instructor, GameType, GameSession

class Command(BaseCommand):
    help = 'Populate database with sample fitness classes, instructors, and users'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')

        users = [
            User.objects.get_or_create(
                username='john_doe',
                email='john@example.com',
                defaults={'first_name': 'John', 'last_name': 'Doe'}
            )[0],
            User.objects.get_or_create(
                username='jane_smith',
                email='jane@example.com',
                defaults={'first_name': 'Jane', 'last_name': 'Smith'}
            )[0],
            User.objects.get_or_create(
                username='mike_wilson',
                email='mike@example.com',
                defaults={'first_name': 'Mike', 'last_name': 'Wilson'}
            )[0],
        ]

        for user in users:
            user.set_password('password123')
            user.save()
            Token.objects.get_or_create(user=user)
            self.stdout.write(f'Created user: {user.username} with token')

        instructors = [
            Instructor.objects.get_or_create(name="Sarah Johnson")[0],
            Instructor.objects.get_or_create(name="Mike Chen")[0],
            Instructor.objects.get_or_create(name="Emma Davis")[0],
        ]

        game_types = [
            GameType.objects.get_or_create(fitness_class="YOGA")[0],
            GameType.objects.get_or_create(fitness_class="ZUMBA")[0],
            GameType.objects.get_or_create(fitness_class="HIIT")[0],
        ]

        now = timezone.now()
        
        sessions_data = [
            {
                'game_type': game_types[0],
                'instructor': instructors[0],
                'start_time': now + timedelta(hours=2),
                'end_time': now + timedelta(hours=3),
                'available_slots': 15
            },
            {
                'game_type': game_types[1],
                'instructor': instructors[1],
                'start_time': now + timedelta(hours=4),
                'end_time': now + timedelta(hours=5),
                'available_slots': 20
            },
            {
                'game_type': game_types[2],
                'instructor': instructors[2],
                'start_time': now + timedelta(hours=6),
                'end_time': now + timedelta(hours=7),
                'available_slots': 12
            },
            {
                'game_type': game_types[0],
                'instructor': instructors[1],
                'start_time': now + timedelta(days=1, hours=10),
                'end_time': now + timedelta(days=1, hours=11),
                'available_slots': 18
            },
            {
                'game_type': game_types[1],
                'instructor': instructors[0],
                'start_time': now + timedelta(days=1, hours=14),
                'end_time': now + timedelta(days=1, hours=15),
                'available_slots': 25
            },
            {
                'game_type': game_types[2],
                'instructor': instructors[2],
                'start_time': now + timedelta(days=1, hours=16),
                'end_time': now + timedelta(days=1, hours=17),
                'available_slots': 10
            },
        ]

        for session_data in sessions_data:
            GameSession.objects.get_or_create(
                game_type=session_data['game_type'],
                instructor=session_data['instructor'],
                start_time=session_data['start_time'],
                defaults={
                    'end_time': session_data['end_time'],
                    'available_slots': session_data['available_slots']
                }
            )

        self.stdout.write(
            self.style.SUCCESS('Successfully created sample data')
        ) 