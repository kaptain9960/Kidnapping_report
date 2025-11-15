from django.urls import path
from . import views

app_name = 'law_enforcement'

urlpatterns = [
    # Dashboard
    path('', views.le_dashboard, name='dashboard'),
    
    # Case management
    path('cases/', views.case_list, name='case_list'),
    path('cases/<uuid:report_id>/', views.case_detail, name='case_detail'),
    path('my-cases/', views.my_cases, name='my_cases'),
    
    # Investigation
    path('investigation/<uuid:report_id>/create/', views.create_investigation, name='create_investigation'),
    path('investigation/<int:investigation_id>/', views.investigation_detail, name='investigation_detail'),
    path('investigation/<int:investigation_id>/update/', views.update_investigation, name='update_investigation'),
    path('investigation/<int:investigation_id>/add-note/', views.add_investigation_note, name='add_note'),
    
    # Suspects
    path('investigation/<int:investigation_id>/add-suspect/', views.add_suspect, name='add_suspect'),
    path('suspect/<int:suspect_id>/update/', views.update_suspect, name='update_suspect'),
]