# news/urls.py   (or wherever your main urls are)
from django.urls import path
from .views import ValenilotuListView, ValenilotuDetailView, attendance_dashboard, attendance_create, attendance_take, attendance_detail, attendance_reports, get_members_ajax, main_dashboard, ExportMembersView


app_name = "datahub"


urlpatterns = [
    # List of all churches
    path('valenilotu/',  ValenilotuListView.as_view(),   name='valenilotu_list'),

       
    # Detail page for one church — using slug (recommended for pretty URLs)
    path('valenilotu/<int:pk>/', ValenilotuDetailView.as_view(), name='valenilotu_detail'),    

    # Attendance URLs
    path('attendance/', attendance_dashboard, name='attendance_dashboard'),
    path('attendance/create/', attendance_create, name='attendance_create'),
    path('attendance/<int:session_id>/take/', attendance_take, name='attendance_take'),
    path('attendance/<int:session_id>/', attendance_detail, name='attendance_detail'),
    path('attendance/reports/', attendance_reports, name='attendance_reports'),
    
    # AJAX endpoint
    path('api/members/<int:valenilotu_id>/', get_members_ajax, name='get_members_ajax'),

    # MAIN DASHBOARD
    path('dashboard/', main_dashboard, name='main_dashboard'),

    
    path('valenilotu/<int:pk>/export-members/', ExportMembersView.as_view(), name='export_members'),

  
]