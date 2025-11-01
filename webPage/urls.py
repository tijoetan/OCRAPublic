from django.urls import path
from . import views
urlpatterns = [
    path('', views.home, name="Home"),
    path('people/', views.council_members, name="People"),
    path('events/', views.event, name="Events"),
    path('meeting-minutes/', views.meeting_minutes_page, name="Meeting Minutes"),
    path('meeting-minutes/<minute_name>', views.minute, name="Minute"),
    path('event-page/<event_name>', views.event_page, name="Event"),
    path('budget/', views.budget_page, name="Budget"),
    path('contact-us/', views.contact_page, name="Contact")
]
