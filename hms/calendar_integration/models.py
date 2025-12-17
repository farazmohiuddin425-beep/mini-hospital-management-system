from django.db import models
from accounts.models import User

class UserCalendarCredentials(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    credentials_data = models.TextField()  # Store encrypted JSON
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Calendar credentials for {self.user.username}"