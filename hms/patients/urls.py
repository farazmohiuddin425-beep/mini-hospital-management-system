from django.urls import path
from . import views

app_name = 'patients'

urlpatterns = [
    path('dashboard/', views.patient_dashboard, name='patient_dashboard'),
    path('doctors/', views.browse_doctors, name='browse_doctors'),
    path('doctors/<int:doctor_id>/availability/', views.doctor_availability, name='doctor_availability'),
]