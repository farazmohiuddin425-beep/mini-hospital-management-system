import os
import json
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from django.conf import settings
from django.urls import reverse
from accounts.models import User
from .models import UserCalendarCredentials

# Define scopes for Google Calendar
SCOPES = ['https://www.googleapis.com/auth/calendar']

def get_google_auth_flow(request):
    """Create OAuth2 flow for Google Calendar"""
    # Build the redirect URI correctly
    redirect_uri = request.build_absolute_uri(reverse('calendar_integration:oauth_callback'))
    
    # OAuth2 configuration
    client_config = {
        "web": {
            "client_id": os.getenv('GOOGLE_CLIENT_ID', ''),  
            "client_secret": os.getenv('GOOGLE_CLIENT_SECRET', ''),
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": [redirect_uri],
        }
    }
    
    flow = Flow.from_client_config(
        client_config, 
        scopes=SCOPES,
        redirect_uri=redirect_uri
    )
    return flow

def save_user_credentials(user, credentials):
    """Save user credentials securely"""
    try:
        # Convert credentials to dictionary
        creds_dict = {
            'token': credentials.token,
            'refresh_token': credentials.refresh_token,
            'token_uri': credentials.token_uri,
            'client_id': credentials.client_id,
            'client_secret': credentials.client_secret,
            'scopes': credentials.scopes,
        }
        
        # Save to database as JSON
        creds_json = json.dumps(creds_dict)
        
        # Save or update credentials
        cred_obj, created = UserCalendarCredentials.objects.update_or_create(
            user=user,
            defaults={'credentials_data': creds_json}
        )
        return True
    except Exception as e:
        print(f"Error saving credentials: {e}")
        return False

def load_user_credentials(user):
    """Load user credentials"""
    try:
        cred_obj = UserCalendarCredentials.objects.get(user=user)
        creds_dict = json.loads(cred_obj.credentials_data)
        
        # Create credentials object
        from google.oauth2.credentials import Credentials
        credentials = Credentials(
            token=creds_dict['token'],
            refresh_token=creds_dict.get('refresh_token'),
            token_uri=creds_dict['token_uri'],
            client_id=creds_dict['client_id'],
            client_secret=creds_dict['client_secret'],
            scopes=creds_dict['scopes']
        )
        return credentials
    except UserCalendarCredentials.DoesNotExist:
        return None
    except Exception as e:
        print(f"Error loading credentials: {e}")
        return None

def get_calendar_service(user):
    """Get Google Calendar service for a user"""
    try:
        # Load credentials from database
        creds = load_user_credentials(user)
        if not creds:
            print(f"No credentials found for user {user.username}")
            return None
            
        # Refresh if expired
        if creds.expired and creds.refresh_token:
            creds.refresh(Request())
            # Save refreshed credentials
            save_user_credentials(user, creds)
            
        service = build('calendar', 'v3', credentials=creds)
        return service
    except Exception as e:
        print(f"Error getting calendar service for user {user.username}: {e}")
        return None

def create_calendar_event(service, event_data):
    """Create a calendar event"""
    try:
        event = service.events().insert(calendarId='primary', body=event_data).execute()
        return event
    except Exception as e:
        print(f"Error creating calendar event: {e}")
        return None

def create_appointment_event_data(booking):
    """Create calendar event data for appointment"""
    try:
        # Format date and time properly for Google Calendar
        from datetime import datetime, timedelta
        
        # Create datetime strings in ISO format
        start_datetime = f"{booking.slot.date}T{booking.slot.start_time}"
        end_datetime = f"{booking.slot.date}T{booking.slot.end_time}"
        
        # Event for doctor
        doctor_event = {
            'summary': f'Appointment with {booking.patient.username}',
            'description': f'Patient: {booking.patient.username}\nAppointment booking for Hospital Management System',
            'start': {
                'dateTime': start_datetime,
                'timeZone': 'UTC',
            },
            'end': {
                'dateTime': end_datetime,
                'timeZone': 'UTC',
            },
            'attendees': [
                {'email': booking.doctor.email},
                {'email': booking.patient.email},
            ],
            'reminders': {
                'useDefault': True,
            },
        }

        # Event for patient
        patient_event = {
            'summary': f'Appointment with Dr. {booking.doctor.username}',
            'description': f'Doctor: Dr. {booking.doctor.username}\nAppointment booking for Hospital Management System',
            'start': {
                'dateTime': start_datetime,
                'timeZone': 'UTC',
            },
            'end': {
                'dateTime': end_datetime,
                'timeZone': 'UTC',
            },
            'attendees': [
                {'email': booking.patient.email},
                {'email': booking.doctor.email},
            ],
            'reminders': {
                'useDefault': True,
            },
        }

        return {
            'doctor_event': doctor_event,
            'patient_event': patient_event
        }
    except Exception as e:
        print(f"Error creating appointment event data: {e}")
        return None

def create_calendar_events_for_booking(booking):
    """
    Create calendar events in both doctor's and patient's calendars using Google Calendar API.
    This is the main function that gets called when booking is confirmed.
    """
    try:
        print(f"Creating calendar events for booking {booking.id}")
        
        # Create event data
        events_data = create_appointment_event_data(booking)
        if not events_data:
            print("Failed to create appointment event data")
            return False
            
        # Get calendar services for both users
        doctor_service = get_calendar_service(booking.doctor)
        patient_service = get_calendar_service(booking.patient)
        
        if not doctor_service:
            print(f"No calendar service available for doctor {booking.doctor.username}")
            # Continue with patient service if doctor service fails
        else:
            print(f"Got calendar service for doctor {booking.doctor.username}")
            
        if not patient_service:
            print(f"No calendar service available for patient {booking.patient.username}")
            # Continue with doctor service if patient service fails
        else:
            print(f"Got calendar service for patient {booking.patient.username}")
        
        # Track success of each event creation
        doctor_success = False
        patient_success = False
        
        # Create doctor's event
        if doctor_service:
            try:
                doctor_event_result = create_calendar_event(doctor_service, events_data['doctor_event'])
                if doctor_event_result:
                    doctor_success = True
                    print(f"Successfully created doctor event: {doctor_event_result.get('id')}")
                else:
                    print("Failed to create doctor event")
            except Exception as e:
                print(f"Error creating doctor event: {e}")
        else:
            print("Skipping doctor event creation - no service available")
        
        # Create patient's event
        if patient_service:
            try:
                patient_event_result = create_calendar_event(patient_service, events_data['patient_event'])
                if patient_event_result:
                    patient_success = True
                    print(f"Successfully created patient event: {patient_event_result.get('id')}")
                else:
                    print("Failed to create patient event")
            except Exception as e:
                print(f"Error creating patient event: {e}")
        else:
            print("Skipping patient event creation - no service available")
        
        # Return success if at least one event was created
        if doctor_success or patient_success:
            print(f"Calendar events created successfully for booking {booking.id}")
            return True
        else:
            print(f"Failed to create any calendar events for booking {booking.id}")
            return False
            
    except Exception as e:
        print(f"Error in create_calendar_events_for_booking: {e}")
        return False