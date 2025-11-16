from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'templates', views.NotificationTemplateViewSet)
router.register(r'notifications', views.NotificationViewSet)
router.register(r'rules', views.NotificationRuleViewSet)
router.register(r'regulatory', views.RegulatoryNotificationViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
