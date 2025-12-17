from django.shortcuts import redirect
from django.contrib import messages

class RoleBasedAccessMiddleware:
    """
    Middleware to enforce role-based access control.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        return response

    def process_view(self, request, view_func, view_args, view_kwargs):
        # Skip middleware for auth-related views
        if request.path.startswith('/accounts/') or request.path in ['/', '/admin/']:
            return None
            
        # Check if user is authenticated
        if not request.user.is_authenticated:
            return None
            
        # Enforce role-based access
        if request.path.startswith('/doctors/') and not request.user.is_doctor():
            messages.error(request, "Access denied. Doctors only.")
            return redirect('dashboard')
            
        if request.path.startswith('/patients/') and not request.user.is_patient():
            messages.error(request, "Access denied. Patients only.")
            return redirect('dashboard')
            
        return None