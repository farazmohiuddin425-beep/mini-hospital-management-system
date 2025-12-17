from django.db import models
from accounts.models import User
from doctors.models import AvailabilitySlot

class Booking(models.Model):
    """
    Represents a confirmed appointment booking.
    """
    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    doctor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='appointments')
    slot = models.OneToOneField(AvailabilitySlot, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.patient.username} -> Dr. {self.doctor.username} on {self.slot.date}"