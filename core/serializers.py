
from rest_framework import serializers
from .models import Alert, UserAlertStatus, Team, UserProfile
from django.contrib.auth.models import User

class TeamSerializer(serializers.ModelSerializer):
    class Meta:
        model = Team
        fields = ['id', 'name', 'description']

class UserSerializer(serializers.ModelSerializer):
    team_name = serializers.CharField(source='userprofile.team.name', read_only=True)
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'team_name']

class AlertSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    target_teams_details = TeamSerializer(source='target_teams', many=True, read_only=True)
    target_users_details = UserSerializer(source='target_users', many=True, read_only=True)
    is_active = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Alert
        fields = '__all__'

class UserAlertStatusSerializer(serializers.ModelSerializer):
    alert_details = AlertSerializer(source='alert', read_only=True)
    is_snoozed = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = UserAlertStatus
        fields = '__all__'

class SnoozeAlertSerializer(serializers.Serializer):
    snooze_until = serializers.DateTimeField(required=False)
    
    def validate_snooze_until(self, value):
        if value and value <= timezone.now():
            raise serializers.ValidationError("Snooze time must be in the future")
        return value

class AnalyticsSerializer(serializers.Serializer):
    total_alerts = serializers.IntegerField()
    active_alerts = serializers.IntegerField()
    alerts_delivered = serializers.IntegerField()
    alerts_read = serializers.IntegerField()
    snoozed_count = serializers.IntegerField()
    severity_breakdown = serializers.DictField()