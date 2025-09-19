from django.urls import path
from . import views

app_name = 'output'

urlpatterns = [
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('generation/', views.document_generation_view, name='document_generation'),
]
