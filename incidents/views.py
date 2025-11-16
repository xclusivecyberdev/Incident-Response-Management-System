"""
Views for incident management.
"""
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Count
from django.utils import timezone
from datetime import timedelta
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend

from .models import (
    Incident, IncidentUpdate, TimelineEvent,
    Stakeholder, IncidentMetric
)
from .serializers import (
    IncidentSerializer, IncidentListSerializer, IncidentUpdateSerializer,
    TimelineEventSerializer, StakeholderSerializer, IncidentMetricSerializer
)


@login_required
def incident_list_view(request):
    """Web view for incident list."""
    incidents = Incident.objects.all().select_related('assigned_to', 'reporter')
    context = {
        'incidents': incidents,
    }
    return render(request, 'incidents/incident_list.html', context)


@login_required
def incident_detail_view(request, incident_id):
    """Web view for incident details."""
    incident = get_object_or_404(Incident, incident_id=incident_id)
    updates = incident.updates.all()
    timeline_events = incident.timeline_events.all()
    stakeholders = incident.stakeholders.all()

    context = {
        'incident': incident,
        'updates': updates,
        'timeline_events': timeline_events,
        'stakeholders': stakeholders,
    }
    return render(request, 'incidents/incident_detail.html', context)


class IncidentViewSet(viewsets.ModelViewSet):
    """
    API ViewSet for incidents.
    """
    queryset = Incident.objects.all()
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['severity', 'status', 'category', 'assigned_to', 'escalated']
    search_fields = ['incident_id', 'title', 'description']
    ordering_fields = ['created_at', 'severity', 'sla_deadline']
    ordering = ['-created_at']

    def get_serializer_class(self):
        if self.action == 'list':
            return IncidentListSerializer
        return IncidentSerializer

    def perform_create(self, serializer):
        serializer.save(reporter=self.request.user)

    @action(detail=True, methods=['post'])
    def assign(self, request, pk=None):
        """Assign incident to a user."""
        incident = self.get_object()
        user_id = request.data.get('user_id')

        try:
            from django.contrib.auth.models import User
            user = User.objects.get(id=user_id)
            incident.assigned_to = user
            incident.status = 'assigned'
            incident.assigned_at = timezone.now()
            incident.save()

            IncidentUpdate.objects.create(
                incident=incident,
                user=request.user,
                update_type='assignment',
                content=f'Incident assigned to {user.username}'
            )

            return Response({'status': 'Incident assigned'})
        except User.DoesNotExist:
            return Response(
                {'error': 'User not found'},
                status=status.HTTP_400_BAD_REQUEST
            )

    @action(detail=True, methods=['post'])
    def escalate(self, request, pk=None):
        """Escalate incident."""
        incident = self.get_object()
        incident.escalated = True
        incident.escalation_level += 1
        incident.save()

        IncidentUpdate.objects.create(
            incident=incident,
            user=request.user,
            update_type='escalation',
            content=f'Incident escalated to level {incident.escalation_level}'
        )

        return Response({'status': 'Incident escalated'})

    @action(detail=True, methods=['post'])
    def close(self, request, pk=None):
        """Close incident."""
        incident = self.get_object()
        incident.status = 'closed'
        incident.closed_at = timezone.now()
        incident.save()

        IncidentUpdate.objects.create(
            incident=incident,
            user=request.user,
            update_type='status_change',
            content='Incident closed'
        )

        return Response({'status': 'Incident closed'})

    @action(detail=False, methods=['get'])
    def dashboard_stats(self, request):
        """Get dashboard statistics."""
        now = timezone.now()
        last_30_days = now - timedelta(days=30)

        stats = {
            'total_incidents': Incident.objects.count(),
            'open_incidents': Incident.objects.exclude(status='closed').count(),
            'critical_incidents': Incident.objects.filter(severity='critical', status__in=['new', 'assigned', 'investigating']).count(),
            'sla_breached': Incident.objects.filter(sla_deadline__lt=now, status__in=['new', 'assigned', 'investigating']).count(),
            'incidents_last_30_days': Incident.objects.filter(created_at__gte=last_30_days).count(),
            'by_severity': dict(Incident.objects.values('severity').annotate(count=Count('id')).values_list('severity', 'count')),
            'by_status': dict(Incident.objects.values('status').annotate(count=Count('id')).values_list('status', 'count')),
            'by_category': dict(Incident.objects.values('category').annotate(count=Count('id')).values_list('category', 'count')),
        }

        return Response(stats)


class IncidentUpdateViewSet(viewsets.ModelViewSet):
    """API ViewSet for incident updates."""
    queryset = IncidentUpdate.objects.all()
    serializer_class = IncidentUpdateSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['incident', 'update_type']

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class TimelineEventViewSet(viewsets.ModelViewSet):
    """API ViewSet for timeline events."""
    queryset = TimelineEvent.objects.all()
    serializer_class = TimelineEventSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['incident', 'event_type', 'severity']
    ordering_fields = ['event_time']
    ordering = ['event_time']

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class StakeholderViewSet(viewsets.ModelViewSet):
    """API ViewSet for stakeholders."""
    queryset = Stakeholder.objects.all()
    serializer_class = StakeholderSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['incident', 'stakeholder_type']

    def perform_create(self, serializer):
        serializer.save(added_by=self.request.user)
