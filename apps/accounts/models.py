from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import uuid
from django.contrib.auth.models import AbstractUser
from django.conf import settings

class Report(models.Model):
    STATUS_CHOICES = [
        ('new', 'New'),
        ('investigating', 'Under Investigation'),
        ('active', 'Active Case'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ]
    
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ]
    
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ]
    
    # Report Identification
    report_number = models.CharField(max_length=20, unique=True, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='accounts_report_updates')
    anonymous = models.BooleanField(default=False)
    
    # Victim Information
    victim_name = models.CharField(max_length=255)
    victim_age = models.IntegerField()
    victim_gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    victim_description = models.TextField()
    
    # Incident Details
    incident_date = models.DateField()
    incident_time = models.TimeField()
    incident_timezone = models.CharField(max_length=10, default='WAT')
    incident_location = models.TextField()
    incident_city = models.CharField(max_length=100)
    incident_state = models.CharField(max_length=100)
    incident_country = models.CharField(max_length=100, default='Nigeria')
    gps_latitude = models.CharField(max_length=50, blank=True, null=True)
    gps_longitude = models.CharField(max_length=50, blank=True, null=True)
    
    # Circumstances
    circumstances = models.TextField()
    audio_statement = models.FileField(upload_to='audio_statements/', blank=True, null=True)
    
    # Suspect Information
    number_of_suspects = models.IntegerField(blank=True, null=True)
    weapons_used = models.CharField(max_length=255, blank=True, null=True)
    suspect_description = models.TextField(blank=True, null=True)
    vehicle_description = models.TextField(blank=True, null=True)
    vehicle_license_plate = models.CharField(max_length=50, blank=True, null=True)
    direction_of_travel = models.TextField(blank=True, null=True)
    witnesses = models.TextField(blank=True, null=True)
    
    # Additional Information
    ransom_demand = models.TextField(blank=True, null=True)
    previous_threats = models.TextField(blank=True, null=True)
    police_report_number = models.CharField(max_length=100, blank=True, null=True)
    additional_info = models.TextField(blank=True, null=True)
    
    # Contact Information (if not anonymous)
    contact_name = models.CharField(max_length=255, blank=True, null=True)
    relationship_to_victim = models.CharField(max_length=100, blank=True, null=True)
    contact_phone = models.CharField(max_length=20, blank=True, null=True)
    contact_email = models.EmailField(blank=True, null=True)
    contact_address = models.TextField(blank=True, null=True)
    preferred_contact_method = models.CharField(max_length=50, blank=True, null=True)
    
    # Status and Priority
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    is_urgent = models.BooleanField(default=False)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Kidnapping Report'
        verbose_name_plural = 'Kidnapping Reports'
    
    def save(self, *args, **kwargs):
        if not self.report_number:
            # Generate unique report number: KR-YYYY-XXXXXX
            year = timezone.now().year
            random_id = str(uuid.uuid4().int)[:6]
            self.report_number = f"KR-{year}-{random_id}"
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.report_number} - {self.victim_name}"
    
    @property
    def days_since_reported(self):
        delta = timezone.now() - self.created_at
        return delta.days


class VictimPhoto(models.Model):
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='victim_photos')
    image = models.ImageField(upload_to='victim_photos/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Photo for {self.report.report_number}"


class EvidenceVideo(models.Model):
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='evidence_videos')
    video = models.FileField(upload_to='evidence_videos/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Video for {self.report.report_number}"


class EvidenceDocument(models.Model):
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='evidence_documents')
    document = models.FileField(upload_to='evidence_documents/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Document for {self.report.report_number}"


class EvidencePhoto(models.Model):
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='evidence_photos')
    image = models.ImageField(upload_to='evidence_photos/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Evidence photo for {self.report.report_number}"


class ReportUpdate(models.Model):
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='accounts_report_updates')
    title = models.CharField(max_length=255)
    description = models.TextField()
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Update for {self.report.report_number} - {self.title}"
    

class UserProfile(AbstractUser):
    USER_TYPE_CHOICES = [
        ('citizen', 'Citizen'),
        ('officer', 'Law Enforcement Officer'),
    ]

    phone_number = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    user_type = models.CharField(max_length=20, choices=USER_TYPE_CHOICES, default='citizen')
    
    # Officer-specific fields
    badge_number = models.CharField(max_length=50, blank=True, null=True)
    department = models.CharField(max_length=100, blank=True, null=True)
    rank = models.CharField(max_length=50, blank=True, null=True)

    def __str__(self):
        return self.username
