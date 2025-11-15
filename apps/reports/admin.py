from django.contrib import admin
from .models import KidnappingReport, Report, ReportUpdate, Evidence, Witness


# --- KidnappingReportAdmin ---
@admin.register(KidnappingReport)
class KidnappingReportAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'victim_name', 'incident_city', 'status', 'priority', 'created_at')
    list_filter = ('status', 'priority', 'victim_gender', ('created_at', admin.DateFieldListFilter))
    search_fields = ('title', 'description', 'victim_name', 'incident_city', 'incident_state')
    readonly_fields = ('id', 'created_at', 'updated_at', 'resolved_at')
    fieldsets = (
        ('Report Information', {
            'fields': ('id', 'title', 'description', 'status', 'priority')
        }),
        ('Victim Details', {
            'fields': ('victim_name', 'victim_age', 'victim_gender', 'victim_photo')
        }),
        ('Incident Details', {
            'fields': ('incident_city', 'incident_state', 'incident_address', 'incident_date')
        }),
        ('Assignment', {
            'fields': ('reported_by', 'assigned_officer')
        }),
        ('Contact Information', {
            'fields': ('contact_phone', 'contact_email')
        }),
        ('Additional Information', {
            'fields': ('suspect_description', 'additional_notes', 'attachment')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'resolved_at')
        }),
    )


# --- ReportAdmin ---
@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'status', 'category', 'reported_by', 'assigned_officer', 'date_reported')
    list_filter = ('status', 'category', ('date_reported', admin.DateFieldListFilter))
    search_fields = ('title', 'description', 'location', 'category')
    readonly_fields = ('id', 'date_reported', 'last_updated')


# --- ReportUpdateAdmin ---
@admin.register(ReportUpdate)
class ReportUpdateAdmin(admin.ModelAdmin):
    list_display = ('id', 'report_title', 'updated_by_name', 'updated_at')
    list_filter = (('updated_at', admin.DateFieldListFilter),)
    search_fields = ('update_text', 'report__title')
    readonly_fields = ('updated_at',)
    
    def report_title(self, obj):
        return obj.report.title if obj.report else '-'
    report_title.short_description = 'Report'
    
    def updated_by_name(self, obj):
        return obj.updated_by.user.username if obj.updated_by and obj.updated_by.user else '-'
    updated_by_name.short_description = 'Updated By'


# --- EvidenceAdmin ---
@admin.register(Evidence)
class EvidenceAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'report_title', 'added_by', 'date_added')
    list_filter = (('date_added', admin.DateFieldListFilter),)
    search_fields = ('title', 'description', 'report__title')
    readonly_fields = ('date_added',)
    
    def report_title(self, obj):
        return obj.report.title if obj.report else '-'
    report_title.short_description = 'Report'


# --- WitnessAdmin ---
@admin.register(Witness)
class WitnessAdmin(admin.ModelAdmin):
    list_display = ('id', 'full_name', 'report_title', 'contact_info', 'is_verified', 'date_added')
    list_filter = ('is_verified', ('date_added', admin.DateFieldListFilter))
    search_fields = ('full_name', 'contact_info', 'statement', 'report__title')
    readonly_fields = ('date_added',)
    
    def report_title(self, obj):
        return obj.report.title if obj.report else '-'
    report_title.short_description = 'Report'