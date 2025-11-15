from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    # Report management
    path('', views.report_list, name='report-list'),
    path('report-form/', views.file_report, name='report-form'),
    path('my-reports/', views.my_reports, name='my_reports'),
    path('<uuid:report_id>/', views.report_detail, name='detail'),
    path('<uuid:report_id>/edit/', views.edit_report, name='edit'),
    path('<uuid:report_id>/delete/', views.delete_report, name='delete'),
    path('file/', views.file, name='file'),
    # path('report-list/', views.report_list, name='report-list'),

    # Evidence
    path('<uuid:report_id>/add-evidence/', views.add_evidence, name='add_evidence'),
    path('evidence/<int:evidence_id>/delete/', views.delete_evidence, name='delete_evidence'),
    
    # Witnesses
    path('<uuid:report_id>/add-witness/', views.add_witness, name='add_witness'),
    path('witness/<int:witness_id>/delete/', views.delete_witness, name='delete_witness'),
    
    # Status updates (for officers/admins)
    path('<uuid:report_id>/update-status/', views.update_status, name='update_status'),
    path('<uuid:report_id>/assign-officer/', views.assign_officer, name='assign_officer'),
]