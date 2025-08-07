from rest_framework import serializers
from django.contrib.auth.models import User
from .models import GameSession, Booking, GameType, Instructor

class GameTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = GameType
        fields = ['id', 'fitness_class']

class InstructorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Instructor
        fields = ['id', 'name']

class GameSessionSerializer(serializers.ModelSerializer):
    game_type = GameTypeSerializer(read_only=True)
    instructor = InstructorSerializer(read_only=True)
    
    class Meta:
        model = GameSession
        fields = ['id', 'game_type', 'start_time', 'end_time', 'instructor', 'available_slots']

class BookingCreateSerializer(serializers.Serializer):
    class_id = serializers.IntegerField()
    client_name = serializers.CharField(max_length=100)

class BookingViewSerializer(serializers.ModelSerializer):
    class_name = serializers.SerializerMethodField()
    instructor = serializers.SerializerMethodField()
    session_details = serializers.SerializerMethodField()
    user_email = serializers.SerializerMethodField()

    class Meta:
        model = Booking
        fields = ['id', 'class_name', 'instructor', 'session_details', 'client_name', 'user_email']

    def get_class_name(self, obj):
        return obj.session.game_type.fitness_class

    def get_instructor(self, obj):
        return obj.session.instructor.name

    def get_session_details(self, obj):
        return {
            'start_time': obj.session.start_time,
            'end_time': obj.session.end_time,
            'available_slots': obj.session.available_slots
        }

    def get_user_email(self, obj):
        return obj.user.email