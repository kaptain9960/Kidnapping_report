import uuid
from django.db import models
from django.contrib.auth import get_user_model
from apps.accounts.models import UserProfile

User = get_user_model()


# ------------------------------
# CASE REPORT MODEL
# ------------------------------
class CaseReport(models.Model):
    """Represents an incident or case report submitted for investigation."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    description = models.TextField()
    reported_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='reported_cases')
    location = models.CharField(max_length=255, blank=True)
    status_choices = [
        ('OPEN', 'Open'),
        ('UNDER_INVESTIGATION', 'Under Investigation'),
        ('CLOSED', 'Closed'),
    ]
    status = models.CharField(max_length=30, choices=status_choices, default='OPEN')
    date_reported = models.DateTimeField(auto_now_add=True)
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"


# ------------------------------
# INVESTIGATION MODEL
# ------------------------------
class Investigation(models.Model):
    """Represents the process of investigating a specific case report."""
    case = models.ForeignKey(CaseReport, on_delete=models.CASCADE, related_name='investigations')
    officer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='lead_investigations')

    INVESTIGATION_STATUS_CHOICES = [
        ('ONGOING', 'Ongoing'),
        ('SUSPENDED', 'Suspended'),
        ('COMPLETED', 'Completed'),
    ]
    investigation_status = models.CharField(max_length=20, choices=INVESTIGATION_STATUS_CHOICES, default='ONGOING')

    findings = models.TextField(blank=True)
    actions_taken = models.TextField(blank=True)
    leads = models.TextField(blank=True)

    # Multiple team members can work on an investigation
    team_members = models.ManyToManyField(User, related_name='team_investigations', blank=True)

    start_date = models.DateField(auto_now_add=True)
    end_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Investigation #{self.id} - {self.case.title}"

    class Meta:
        ordering = ['-created_at']


# ------------------------------
# INVESTIGATION NOTE MODEL
# ------------------------------
class InvestigationNote(models.Model):
    """Notes added by officers during an investigation."""
    investigation = models.ForeignKey(Investigation, on_delete=models.CASCADE, related_name='notes')
    officer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='investigation_notes')
    note = models.TextField()
    is_confidential = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Note by {self.officer} ({'Confidential' if self.is_confidential else 'Public'})"

    class Meta:
        ordering = ['-created_at']


# ------------------------------
# SUSPECT INFORMATION MODEL
# ------------------------------
class SuspectInformation(models.Model):
    """Information about a suspect linked to an investigation."""
    investigation = models.ForeignKey(Investigation, on_delete=models.CASCADE, related_name='suspect_information')
    name = models.CharField(max_length=255)
    alias = models.CharField(max_length=255, blank=True)
    age_estimate = models.PositiveIntegerField(null=True, blank=True)

    GENDER_CHOICES = [
        ('MALE', 'Male'),
        ('FEMALE', 'Female'),
        ('OTHER', 'Other'),
    ]
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True)

    description = models.TextField(blank=True)
    last_known_location = models.CharField(max_length=255, blank=True)
    photo = models.ImageField(upload_to='suspect_photos/', blank=True, null=True)

    arrested = models.BooleanField(default=False)
    arrest_date = models.DateField(null=True, blank=True)
    date_added = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({'Arrested' if self.arrested else 'At Large'})"

    class Meta:
        ordering = ['-date_added']


class CaseAssignment(models.Model):
    investigation = models.ForeignKey(Investigation, on_delete=models.CASCADE, related_name='assignments')
    officer = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    assigned_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.officer.user.username} assigned to {self.investigation.case_number}"

