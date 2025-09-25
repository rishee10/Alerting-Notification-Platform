from django.shortcuts import render

# Create your views here.

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.db.models import Count, Q
from .models import Alert, UserAlertStatus, Team
from .serializers import (
    AlertSerializer, UserAlertStatusSerializer, 
    SnoozeAlertSerializer, AnalyticsSerializer, TeamSerializer
)
from .services import AlertService, NotificationService
from .patterns.states import UserAlertStateContext

class IsAdminUser(IsAuthenticated):
    def has_permission(self, request, view):
        return super().has_permission(request, view) and request.user.userprofile.is_admin

class AlertViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = AlertSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['severity', 'status']
    
    def get_queryset(self):
        user = self.request.user
        
        if hasattr(user, 'userprofile') and user.userprofile.is_admin:
            return Alert.objects.all()
        else:
            # Non-admin users only see alerts targeted to them
            user_teams = [user.userprofile.team] if user.userprofile.team else []
            user_alerts = UserAlertStatus.objects.filter(user=user).values_list('alert', flat=True)
            
            return Alert.objects.filter(
                Q(visibility_scope='organization') |
                Q(visibility_scope='team', target_teams__in=user_teams) |
                Q(visibility_scope='user', target_users=user) |
                Q(id__in=user_alerts)
            ).distinct()
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            self.permission_classes = [IsAdminUser]
        return super().get_permissions()
    
    def perform_create(self, serializer):
        alert = AlertService.create_alert(
            created_by=self.request.user,
            **serializer.validated_data
        )
        serializer.instance = alert
    
    @action(detail=False, methods=['get'])
    def analytics(self, request):
        total_alerts = Alert.objects.count()
        active_alerts = Alert.objects.filter(status='active', is_active=True).count()
        
        alerts_delivered = UserAlertStatus.objects.count()
        alerts_read = UserAlertStatus.objects.filter(is_read=True).count()
        snoozed_count = UserAlertStatus.objects.filter(
            snoozed_until__gt=timezone.now()
        ).count()
        
        severity_breakdown = Alert.objects.values('severity').annotate(
            count=Count('id')
        )
        
        data = {
            'total_alerts': total_alerts,
            'active_alerts': active_alerts,
            'alerts_delivered': alerts_delivered,
            'alerts_read': alerts_read,
            'snoozed_count': snoozed_count,
            'severity_breakdown': {item['severity']: item['count'] for item in severity_breakdown}
        }
        
        serializer = AnalyticsSerializer(data)
        return Response(serializer.data)

class UserAlertViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = UserAlertStatusSerializer
    
    def get_queryset(self):
        return UserAlertStatus.objects.filter(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        user_alert = self.get_object()
        user_alert.is_read = True
        user_alert.save()
        return Response({'status': 'marked as read'})
    
    @action(detail=True, methods=['post'])
    def mark_unread(self, request, pk=None):
        user_alert = self.get_object()
        user_alert.is_read = False
        user_alert.save()
        return Response({'status': 'marked as unread'})
    
    @action(detail=True, methods=['post'])
    def snooze(self, request, pk=None):
        user_alert = self.get_object()
        serializer = SnoozeAlertSerializer(data=request.data)
        
        if serializer.is_valid():
            snooze_until = serializer.validated_data.get('snooze_until')
            
            if not snooze_until:
                # Default snooze until end of day
                tomorrow = timezone.now() + timezone.timedelta(days=1)
                snooze_until = tomorrow.replace(hour=0, minute=0, second=0, microsecond=0)
            
            state_context = UserAlertStateContext(user_alert)
            if not state_context.can_snooze():
                return Response(
                    {'error': 'Cannot snooze this alert'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            user_alert.snoozed_until = snooze_until
            user_alert.save()
            
            return Response({'status': 'snoozed until {}'.format(snooze_until)})
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class TeamViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = Team.objects.all()
    serializer_class = TeamSerializer