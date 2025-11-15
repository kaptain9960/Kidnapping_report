from django.contrib import admin
from .models import Investigation, InvestigationNote, CaseAssignment, SuspectInformation, CaseReport

# --- CaseReportAdmin ---
@admin.register(CaseReport)
class CaseReportAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'reported_by', 'status', 'date_reported', 'last_updated')
    list_filter = ('status', ('date_reported', admin.DateFieldListFilter))
    search_fields = ('title', 'description', 'location')
    readonly_fields = ('id', 'date_reported', 'last_updated')


# --- InvestigationAdmin ---
@admin.register(Investigation)
class InvestigationAdmin(admin.ModelAdmin):
    list_display = ('id', 'case_title', 'officer_name', 'investigation_status', 'start_date')
    list_filter = ('investigation_status', ('start_date', admin.DateFieldListFilter))
    search_fields = ('case__title', 'officer__username', 'findings')
    readonly_fields = ('created_at', 'updated_at')
    filter_horizontal = ('team_members',)

    def case_title(self, obj):
        return obj.case.title if obj.case else '-'
    case_title.short_description = 'Case'

    def officer_name(self, obj):
        return obj.officer.username if obj.officer else '-'
    officer_name.short_description = 'Lead Officer'


# --- InvestigationNoteAdmin ---
@admin.register(InvestigationNote)
class InvestigationNoteAdmin(admin.ModelAdmin):
    list_display = ('id', 'investigation', 'officer', 'is_confidential', 'created_at')
    list_filter = ('is_confidential', ('created_at', admin.DateFieldListFilter))
    search_fields = ('note', 'officer__username')
    readonly_fields = ('created_at',)


# --- CaseAssignmentAdmin ---
@admin.register(CaseAssignment)
class CaseAssignmentAdmin(admin.ModelAdmin):
    list_display = ('id', 'investigation_display', 'officer_name', 'assigned_at')
    list_filter = (('assigned_at', admin.DateFieldListFilter),)
    search_fields = ('officer__user__username', 'investigation__case__title')
    readonly_fields = ('assigned_at',)

    def investigation_display(self, obj):
        return str(obj.investigation) if obj.investigation else '-'
    investigation_display.short_description = 'Investigation'

    def officer_name(self, obj):
        return obj.officer.user.username if obj.officer and obj.officer.user else '-'
    officer_name.short_description = 'Officer'


# --- SuspectInformationAdmin ---
@admin.register(SuspectInformation)
class SuspectInformationAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'alias', 'gender', 'arrested', 'investigation_display', 'date_added')
    list_filter = ('arrested', 'gender', ('date_added', admin.DateFieldListFilter))
    search_fields = ('name', 'alias', 'description', 'last_known_location')
    readonly_fields = ('date_added',)

    def investigation_display(self, obj):
        return str(obj.investigation) if obj.investigation else '-'
    investigation_display.short_description = 'Investigation'