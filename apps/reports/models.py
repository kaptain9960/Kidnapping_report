import uuid
from django.db import models
from django.contrib.auth import get_user_model
from django.contrib.auth.models import User
from apps.accounts.models import UserProfile
from django.conf import settings

User = get_user_model()


# ------------------------------
# REPORT MODEL
# ------------------------------
class KidnappingReport(models.Model):
    """Model for reporting kidnapping incidents."""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('investigating', 'Investigating'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ]

    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]

    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
        ('unknown', 'Unknown'),
    ]

    # Unique ID for each report
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # General info
    title = models.CharField(max_length=255)
    description = models.TextField()

    # Victim details
    victim_name = models.CharField(max_length=255)
    victim_age = models.PositiveIntegerField(null=True, blank=True)
    victim_gender = models.CharField(max_length=10, choices=GENDER_CHOICES, default='unknown')
    victim_photo = models.ImageField(upload_to='kidnapping/victims/', null=True, blank=True)

    # Incident location and date
    incident_city = models.CharField(max_length=150)
    incident_state = models.CharField(max_length=150, blank=True)
    incident_address = models.CharField(max_length=255, blank=True)
    incident_date = models.DateField(null=True, blank=True)

    # Status tracking
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')

    # Reported by / assigned officer
    reported_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name='kidnapping_reports'
    )
    assigned_officer = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_kidnapping_reports'
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    # Extra information
    contact_phone = models.CharField(max_length=20, blank=True)
    contact_email = models.EmailField(blank=True)
    suspect_description = models.TextField(blank=True)
    additional_notes = models.TextField(blank=True)

    # Optional attachments
    assigned_to = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name='assigned_cases'
    )
    attachment = models.FileField(upload_to='kidnapping/attachments/', null=True, blank=True)

    def __str__(self):
        return f"{self.title} - {self.incident_city} ({self.get_status_display()})"

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Kidnapping Report"
        verbose_name_plural = "Kidnapping Reports"

    # --- Helper methods for analytics ---
    def is_resolved(self):
        return self.status == 'resolved'

    def days_to_resolve(self):
        if self.is_resolved() and self.resolved_at:
            return (self.resolved_at - self.created_at).days
        return None
    
class Report(models.Model):
    """Main report model for filing and managing incidents."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    description = models.TextField()

    # Who filed the report
    reported_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name='filed_reports'
    )

    # Assigned officer (for investigation or follow-up)
    assigned_officer = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_reports'
    )

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('UNDER_REVIEW', 'Under Review'),
        ('INVESTIGATING', 'Investigating'),
        ('RESOLVED', 'Resolved'),
        ('REJECTED', 'Rejected'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')

    category = models.CharField(max_length=100, blank=True)
    location = models.CharField(max_length=255, blank=True)
    incident_date = models.DateField(null=True, blank=True)

    date_reported = models.DateTimeField(auto_now_add=True)
    last_updated = models.DateTimeField(auto_now=True)

    attachment = models.FileField(upload_to='report_attachments/', blank=True, null=True)

    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"

    class Meta:
        ordering = ['-date_reported']


class ReportUpdate(models.Model):
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='updates')
    updated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='report_updates' 
    )
    update_text = models.TextField()
    updated_at = models.DateTimeField(auto_now_add=True)

# ------------------------------
# EVIDENCE MODEL
# ------------------------------
class Evidence(models.Model):
    """Evidence linked to a specific report."""
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='evidences')
    added_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='evidence_added')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    file = models.FileField(upload_to='evidence_files/', blank=True, null=True)
    date_added = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Evidence: {self.title} ({self.report.title})"

    class Meta:
        ordering = ['-date_added']


# ------------------------------
# WITNESS MODEL
# ------------------------------
class Witness(models.Model):
    """Witness information related to a report."""
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='witnesses')
    added_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='witness_added')
    full_name = models.CharField(max_length=255)
    contact_info = models.CharField(max_length=255, blank=True)
    statement = models.TextField(blank=True)
    is_verified = models.BooleanField(default=False)
    date_added = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Witness: {self.full_name} ({'Verified' if self.is_verified else 'Unverified'})"

    class Meta:
        ordering = ['-date_added']


