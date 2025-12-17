from django.urls import path
from . import views

app_name = 'doctors'

urlpatterns = [
    path('dashboard/', views.doctor_dashboard, name='doctor_dashboard'),
    path('availability/', views.manage_availability, name='manage_availability'),
    path('availability/delete/<int:slot_id>/', views.delete_slot, name='delete_slot'),
]