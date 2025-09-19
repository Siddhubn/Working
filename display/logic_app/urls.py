from django.urls import path
from . import views

app_name = 'logic_app'

urlpatterns = [
    path('', views.home, name='home'),
    path('analyze/', views.analyze, name='analyze'),
]
