from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import AvailabilitySlot
from .forms import AvailabilitySlotForm
from datetime import date

@login_required
def doctor_dashboard(request):
    if not request.user.is_doctor():
        messages.error(request, "Access denied.")
        return redirect('accounts:dashboard')
    
    # Get upcoming availability slots
    upcoming_slots = AvailabilitySlot.objects.filter(
        doctor=request.user,
        date__gte=date.today(),
        is_booked=False
    ).order_by('date', 'start_time')[:10]
    
    # Get recent bookings
    recent_bookings = request.user.appointments.select_related('patient').order_by('-created_at')[:10]
    
    context = {
        'upcoming_slots': upcoming_slots,
        'recent_bookings': recent_bookings
    }
    return render(request, 'doctors/dashboard.html', context)

@login_required
def manage_availability(request):
    if not request.user.is_doctor():
        messages.error(request, "Access denied.")
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        form = AvailabilitySlotForm(request.POST)
        if form.is_valid():
            date_val = form.cleaned_data['date']
            start_time = form.cleaned_data['start_time']
            
            # Check if slot already exists
            existing_slot = AvailabilitySlot.objects.filter(
                doctor=request.user,
                date=date_val,
                start_time=start_time
            ).first()
            
            if existing_slot:
                messages.error(request, "You already have a slot at this date and time.")
                return redirect('doctors:manage_availability')
            
            # Validate that slot is in the future
            if date_val < date.today():
                messages.error(request, "Cannot create slots in the past.")
                return redirect('doctors:manage_availability')
            
            # Create new slot
            slot = form.save(commit=False)
            slot.doctor = request.user
            slot.save()
            
            messages.success(request, "Availability slot added successfully.")
            return redirect('doctors:manage_availability')
    else:
        form = AvailabilitySlotForm()
    
    # Get existing slots for display
    slots = AvailabilitySlot.objects.filter(doctor=request.user).order_by('-date', '-start_time')
    
    context = {
        'form': form,
        'slots': slots
    }
    return render(request, 'doctors/manage_availability.html', context)

@login_required
def delete_slot(request, slot_id):
    if not request.user.is_doctor():
        messages.error(request, "Access denied.")
        return redirect('accounts:dashboard')
    
    try:
        slot = AvailabilitySlot.objects.get(id=slot_id, doctor=request.user)
        if slot.is_booked:
            messages.error(request, "Cannot delete booked slots.")
        else:
            slot.delete()
            messages.success(request, "Slot deleted successfully.")
    except AvailabilitySlot.DoesNotExist:
        messages.error(request, "Slot not found.")
    
    return redirect('doctors:manage_availability')