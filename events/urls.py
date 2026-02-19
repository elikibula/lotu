# events/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.calendar, name='calendar'),
    path('event/<int:pk>/', views.EventDetailView.as_view(), name='event_detail'),
    path('events/', views.event_list, name='event_list'),
    path('events/<int:pk>/', views.event_detail, name='event_detail')
]