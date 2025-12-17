"""
Services for integrating with external systems like Google Calendar.
"""
from calendar_integration.services import create_calendar_events_for_booking

def create_calendar_events(booking):
    """
    Create calendar events in both doctor's and patient's calendars using Google Calendar API.
    This function is called from bookings/views.py when an appointment is booked.
    """
    try:
        print(f"Attempting to create calendar events for booking {booking.id}")
        
        # Call the real Google Calendar integration function
        success = create_calendar_events_for_booking(booking)
        
        if success:
            print(f"Successfully created calendar events for booking {booking.id}")
            return True
        else:
            print(f"Failed to create calendar events for booking {booking.id}")
            return False
            
    except Exception as e:
        print(f"Error in create_calendar_events: {e}")
        return False