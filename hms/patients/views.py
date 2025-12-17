from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from accounts.models import User
from doctors.models import AvailabilitySlot
from datetime import date  # Import date

@login_required
def patient_dashboard(request):
    if not request.user.is_patient():
        messages.error(request, "Access denied.")
        return redirect('accounts:dashboard')
    
    # Get recent bookings
    recent_bookings = request.user.bookings.select_related('doctor').order_by('-created_at')[:10]
    
    context = {
        'recent_bookings': recent_bookings
    }
    return render(request, 'patients/dashboard.html', context)

@login_required
def browse_doctors(request):
    if not request.user.is_patient():
        messages.error(request, "Access denied.")
        return redirect('accounts:dashboard')
    
    doctors = User.objects.filter(role='doctor')
    context = {'doctors': doctors}
    return render(request, 'patients/browse_doctors.html', context)

@login_required
def doctor_availability(request, doctor_id):
    if not request.user.is_patient():
        messages.error(request, "Access denied.")
        return redirect('accounts:dashboard')
    
    try:
        doctor = User.objects.get(id=doctor_id, role='doctor')
    except User.DoesNotExist:
        messages.error(request, "Doctor not found.")
        return redirect('patients:browse_doctors')
    
    # Get available slots (future dates, not booked)
    # FIX: Use proper date filtering instead of is_future property
    available_slots = AvailabilitySlot.objects.filter(
        doctor=doctor,
        date__gte=date.today(),  # Filter for future dates
        is_booked=False
    ).order_by('date', 'start_time')
    
    context = {
        'doctor': doctor,
        'available_slots': available_slots
    }
    return render(request, 'patients/doctor_availability.html', context)