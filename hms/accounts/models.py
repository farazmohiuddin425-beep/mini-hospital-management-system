from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    """
    Custom user model with role-based access control.
    """
    ROLE_CHOICES = (
        ('doctor', 'Doctor'),
        ('patient', 'Patient')
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    
    def is_doctor(self):
        return self.role == 'doctor'
        
    def is_patient(self):
        return self.role == 'patient'