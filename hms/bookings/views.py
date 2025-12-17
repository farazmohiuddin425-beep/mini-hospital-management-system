from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
import requests
from django.conf import settings
from accounts.models import User
from doctors.models import AvailabilitySlot
from datetime import date  
from .models import Booking
from .services import create_calendar_events

@login_required
def book_appointment(request, slot_id):
    if not request.user.is_patient():
        messages.error(request, "Access denied.")
        return redirect('accounts:dashboard')
    
    try:
        # Use select_for_update to prevent race conditions
        slot = AvailabilitySlot.objects.select_for_update().get(
            id=slot_id,
            is_booked=False,
            date__gte=date.today()
        )
        
        # Double-check that the slot is still available
        if slot.is_booked:
            messages.error(request, "This slot is no longer available.")
            return redirect('patients:browse_doctors')
        
        # Create booking within atomic transaction
        with transaction.atomic():
            # Mark slot as booked
            slot.is_booked = True
            slot.save()
            
            # Create booking record
            booking = Booking.objects.create(
                patient=request.user,
                doctor=slot.doctor,
                slot=slot
            )
            
            # Create calendar events
            try:
                create_calendar_events(booking)
            except Exception as e:
                print(f"DEBUG: Failed to create calendar events: {e}")
            
            # DEBUG: Notify email service
            try:
                email_service_url = f"{settings.EMAIL_SERVICE_URL}/send-email"
                payload = {
                    "type": "BOOKING_CONFIRMATION",
                    "recipient": request.user.email,
                    "data": {
                        "patient_name": request.user.username,
                        "doctor_name": slot.doctor.username,
                        "date": str(slot.date),
                        "start_time": str(slot.start_time),
                        "end_time": str(slot.end_time)
                    }
                }
                print(f"DEBUG: Calling email service at {email_service_url}")
                print(f"DEBUG: Payload: {payload}")
                
                # Send to patient
                response = requests.post(email_service_url, json=payload, timeout=10)
                print(f"DEBUG: Patient email response: {response.status_code} - {response.text}")
                
                # Also notify doctor
                doctor_payload = {
                    "type": "BOOKING_CONFIRMATION",
                    "recipient": slot.doctor.email,
                    "data": {
                        "patient_name": request.user.username,
                        "doctor_name": slot.doctor.username,
                        "date": str(slot.date),
                        "start_time": str(slot.start_time),
                        "end_time": str(slot.end_time)
                    }
                }
                doctor_response = requests.post(email_service_url, json=doctor_payload, timeout=10)
                print(f"DEBUG: Doctor email response: {doctor_response.status_code} - {doctor_response.text}")
                
            except requests.exceptions.ConnectionError as e:
                print(f"DEBUG: Connection error - Is serverless service running? {e}")
            except requests.exceptions.Timeout as e:
                print(f"DEBUG: Timeout error - Service taking too long: {e}")
            except Exception as e:
                print(f"DEBUG: Failed to notify email service: {e}")
                import traceback
                traceback.print_exc()
            
            messages.success(request, "Appointment booked successfully!")
            return redirect('patients:patient_dashboard')
            
    except AvailabilitySlot.DoesNotExist:
        messages.error(request, "Selected slot is not available.")
        return redirect('patients:browse_doctors')
    except Exception as e:
        messages.error(request, "An error occurred while booking the appointment.")
        import traceback
        traceback.print_exc()
        return redirect('patients:browse_doctors')