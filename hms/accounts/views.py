from django.shortcuts import render, redirect
from django.contrib.auth import login, logout  # Add logout import
from django.contrib.auth.decorators import login_required
from django.contrib import messages
import requests
from django.conf import settings
from .forms import SignUpForm
from .models import User

def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            
            try:
                email_service_url = f"{settings.EMAIL_SERVICE_URL}/send-email"
                payload = {
                    "type": "SIGNUP_WELCOME",
                    "recipient": user.email,
                    "data": {
                        "username": user.username
                    }
                }
                print(f"Calling email service for signup: {email_service_url}")
                print(f"Payload: {payload}")
                response = requests.post(email_service_url, json=payload)
                print(f"Email service response: {response.status_code} - {response.text}")
                
            except Exception as e:
                print(f"Failed to notify email service: {e}")
            
            return redirect('accounts:dashboard')
    else:
        form = SignUpForm()
    return render(request, 'accounts/signup.html', {'form': form})
    

def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('accounts:login')

@login_required
def dashboard(request):
    if request.user.is_doctor():
        return redirect('doctors:doctor_dashboard')
    elif request.user.is_patient():
        return redirect('patients:patient_dashboard')
    else:
        return render(request, 'accounts/dashboard.html')