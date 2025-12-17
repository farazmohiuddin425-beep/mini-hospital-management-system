import os
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from .services import get_google_auth_flow, save_user_credentials

@login_required
def connect_google_calendar(request):
    """Initiate Google Calendar connection"""
    try:
        flow = get_google_auth_flow(request)
        authorization_url, state = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true'
        )
        
        # Store state in session for security
        request.session['google_oauth2_state'] = state
        
        return redirect(authorization_url)
    except Exception as e:
        messages.error(request, f'Failed to initiate Google Calendar connection: {str(e)}')
        return redirect('accounts:dashboard')

@login_required
def oauth_callback(request):
    """Handle OAuth2 callback from Google"""
    # Verify state parameter
    if request.GET.get('state') != request.session.get('google_oauth2_state'):
        messages.error(request, 'Invalid OAuth2 state parameter.')
        return redirect('accounts:dashboard')
    
    try:
        flow = get_google_auth_flow(request)
        flow.fetch_token(authorization_response=request.build_absolute_uri())
        
        # Store credentials
        credentials = flow.credentials
        if save_user_credentials(request.user, credentials):
            messages.success(request, 'Google Calendar connected successfully!')
        else:
            messages.error(request, 'Failed to save Google Calendar credentials.')
        
        return redirect('accounts:dashboard')
        
    except Exception as e:
        messages.error(request, f'Failed to connect Google Calendar: {str(e)}')
        return redirect('accounts:dashboard')

@login_required
def disconnect_google_calendar(request):
    """Disconnect Google Calendar"""
    try:
        # Remove stored credentials
        from .models import UserCalendarCredentials
        UserCalendarCredentials.objects.filter(user=request.user).delete()
        messages.success(request, 'Google Calendar disconnected.')
    except Exception as e:
        messages.error(request, f'Error disconnecting Google Calendar: {str(e)}')
    
    return redirect('accounts:dashboard')