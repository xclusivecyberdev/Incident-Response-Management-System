from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from .models import NotificationTemplate, Notification, NotificationRule, RegulatoryNotification
from .serializers import (
    NotificationTemplateSerializer, NotificationSerializer,
    NotificationRuleSerializer, RegulatoryNotificationSerializer
)

class NotificationTemplateViewSet(viewsets.ModelViewSet):
    queryset = NotificationTemplate.objects.all()
    serializer_class = NotificationTemplateSerializer
    permission_classes = [IsAuthenticated]

class NotificationViewSet(viewsets.ModelViewSet):
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['incident', 'channel', 'status']

class NotificationRuleViewSet(viewsets.ModelViewSet):
    queryset = NotificationRule.objects.all()
    serializer_class = NotificationRuleSerializer
    permission_classes = [IsAuthenticated]

class RegulatoryNotificationViewSet(viewsets.ModelViewSet):
    queryset = RegulatoryNotification.objects.all()
    serializer_class = RegulatoryNotificationSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['incident', 'regulation_type', 'status']
