from django.db import models
from accounts.models import User
from datetime import date as datetime_date  # Avoid naming conflict

class AvailabilitySlot(models.Model):
    doctor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='availability_slots')
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_booked = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['date', 'start_time']
        unique_together = ['doctor', 'date', 'start_time']
    
    def __str__(self):
        return f"{self.doctor.username} - {self.date} {self.start_time}-{self.end_time}"
    
    @property
    def is_future(self):
        """Check if the slot is in the future."""
        return self.date >= datetime_date.today()