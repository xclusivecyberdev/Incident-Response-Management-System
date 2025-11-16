from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'evidence', views.EvidenceViewSet)
router.register(r'chain-of-custody', views.ChainOfCustodyViewSet)
router.register(r'analysis', views.EvidenceAnalysisViewSet)
router.register(r'forensic-images', views.ForensicImageViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
