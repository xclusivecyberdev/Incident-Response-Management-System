"""URL configuration for playbooks app."""
from django.urls import path
from . import views

app_name = 'playbooks'

urlpatterns = [
    path('', views.playbook_list_view, name='playbook_list'),
]
