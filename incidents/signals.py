"""
Signal handlers for incident management.
"""
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.utils import timezone
from .models import Incident, IncidentUpdate


@receiver(pre_save, sender=Incident)
def incident_pre_save(sender, instance, **kwargs):
    """Handle incident pre-save operations."""
    if instance.pk:
        # Get the old instance
        try:
            old_instance = Incident.objects.get(pk=instance.pk)

            # Track status changes
            if old_instance.status != instance.status:
                if instance.status == 'assigned' and not instance.assigned_at:
                    instance.assigned_at = timezone.now()
                elif instance.status == 'closed' and not instance.closed_at:
                    instance.closed_at = timezone.now()

        except Incident.DoesNotExist:
            pass


@receiver(post_save, sender=Incident)
def incident_post_save(sender, instance, created, **kwargs):
    """Handle incident post-save operations."""
    if created:
        # Create initial incident update
        IncidentUpdate.objects.create(
            incident=instance,
            user=instance.reporter,
            update_type='comment',
            content=f'Incident {instance.incident_id} created',
            is_internal=True
        )

        # Create incident metrics
        from .models import IncidentMetric
        IncidentMetric.objects.get_or_create(incident=instance)

    else:
        # Check for important changes
        try:
            old_instance = Incident.objects.get(pk=instance.pk)
        except Incident.DoesNotExist:
            return
