from rest_framework import serializers
from .models import NotificationTemplate, Notification, NotificationRule, RegulatoryNotification

class NotificationTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationTemplate
        fields = '__all__'

class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = '__all__'

class NotificationRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationRule
        fields = '__all__'

class RegulatoryNotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = RegulatoryNotification
        fields = '__all__'
