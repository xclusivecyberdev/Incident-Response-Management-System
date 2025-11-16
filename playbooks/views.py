"""
Views for playbooks.
"""
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend

from .models import (
    Playbook, PlaybookStep, PlaybookExecution,
    StepExecution, PlaybookTemplate
)
from .serializers import (
    PlaybookSerializer, PlaybookStepSerializer,
    PlaybookExecutionSerializer, StepExecutionSerializer,
    PlaybookTemplateSerializer
)


@login_required
def playbook_list_view(request):
    """Web view for playbook list."""
    playbooks = Playbook.objects.filter(is_active=True)
    return render(request, 'playbooks/playbook_list.html', {'playbooks': playbooks})


class PlaybookViewSet(viewsets.ModelViewSet):
    """API ViewSet for playbooks."""
    queryset = Playbook.objects.all()
    serializer_class = PlaybookSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['category', 'is_active', 'is_automated']

    @action(detail=True, methods=['post'])
    def execute(self, request, pk=None):
        """Execute playbook for an incident."""
        playbook = self.get_object()
        incident_id = request.data.get('incident_id')

        if not incident_id:
            return Response(
                {'error': 'incident_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            from incidents.models import Incident
            incident = Incident.objects.get(id=incident_id)

            # Create playbook execution
            execution = PlaybookExecution.objects.create(
                incident=incident,
                playbook=playbook,
                started_by=request.user,
                requires_approval=playbook.requires_approval,
                total_steps=playbook.steps.count()
            )

            # If doesn't require approval, start execution
            if not playbook.requires_approval:
                execution.status = 'running'
                execution.save()
                # Here you would trigger the actual execution (via Celery task)

            return Response(
                PlaybookExecutionSerializer(execution).data,
                status=status.HTTP_201_CREATED
            )

        except Incident.DoesNotExist:
            return Response(
                {'error': 'Incident not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class PlaybookExecutionViewSet(viewsets.ModelViewSet):
    """API ViewSet for playbook executions."""
    queryset = PlaybookExecution.objects.all()
    serializer_class = PlaybookExecutionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['incident', 'playbook', 'status']

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """Approve playbook execution."""
        execution = self.get_object()
        execution.approved_by = request.user
        execution.approved_at = timezone.now()
        execution.status = 'running'
        execution.save()

        return Response({'status': 'Playbook execution approved'})

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel playbook execution."""
        execution = self.get_object()
        execution.status = 'cancelled'
        execution.save()

        return Response({'status': 'Playbook execution cancelled'})


class PlaybookTemplateViewSet(viewsets.ModelViewSet):
    """API ViewSet for playbook templates."""
    queryset = PlaybookTemplate.objects.filter(is_public=True)
    serializer_class = PlaybookTemplateSerializer
    permission_classes = [IsAuthenticated]
