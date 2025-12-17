from django.urls import path
from . import views

app_name = 'calendar_integration'

urlpatterns = [
    path('connect/', views.connect_google_calendar, name='connect'),
    path('oauth/callback/', views.oauth_callback, name='oauth_callback'),
    path('disconnect/', views.disconnect_google_calendar, name='disconnect'),
]