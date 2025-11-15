from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.decorators.cache import never_cache
from .models import Report, Evidence, Witness
from .forms import ReportForm, EvidenceForm, WitnessForm, StatusUpdateForm, AssignOfficerForm


# ------------------------------
# Helper functions
# ------------------------------
def is_officer_or_admin(user):
    """Check if user is an officer or admin."""
    return user.is_staff or getattr(user, 'profile', None) and user.profile.user_type == 'officer'


# ------------------------------
# REPORT MANAGEMENT
# ------------------------------
@login_required
def report_list(request):
    """List all reports (for admins/officers)."""
    if is_officer_or_admin(request.user):
        reports = Report.objects.all().order_by('-date_reported')
    else:
        # Regular users see only their own reports
        reports = Report.objects.filter(reported_by=request.user).order_by('-date_reported')

    return render(request, 'reports/report_list.html', {'reports': reports})

def file(request):
    return render(request, 'reports/report_form.html')

# def report_list(request):
    return render(request, 'reports/report_list.html')

@login_required
def file_report(request):
    """Allow a user to file a new report."""
    if request.method == 'POST':
        form = ReportForm(request.POST, request.FILES)
        if form.is_valid():
            report = form.save(commit=False)
            report.reported_by = request.user
            report.save()
            messages.success(request, "Your report has been successfully submitted!")
            return redirect('reports:detail', report_id=report.id)
        else:
            # Log form errors for debugging
            print("Form Errors:", form.errors)
            # Add errors to messages
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = ReportForm()

    return render(request, 'reports/report_form.html', {'form': form})


@login_required
def my_reports(request):
    """List reports filed by the current user."""
    reports = Report.objects.filter(reported_by=request.user).order_by('-date_reported')
    
    # Calculate statistics
    pending = reports.filter(status='PENDING').count()
    under_review = reports.filter(status='UNDER_REVIEW').count()
    investigating = reports.filter(status='INVESTIGATING').count()
    resolved = reports.filter(status='RESOLVED').count()
    
    context = {
        'reports': reports,
        'pending': pending,
        'investigating': investigating,
        'resolved': resolved,
    }
    return render(request, 'reports/my_reports.html', context)


@login_required
@never_cache
def report_detail(request, report_id):
    """Display detailed information about a specific report."""
    report = get_object_or_404(Report, id=report_id)
    evidences = Evidence.objects.filter(report=report)
    witnesses = Witness.objects.filter(report=report)
    can_edit = report.reported_by == request.user or is_officer_or_admin(request.user)

    return render(request, 'reports/report_detail.html', {
        'report': report,
        'evidences': evidences,
        'witnesses': witnesses,
        'can_edit': can_edit
    })


@login_required
def edit_report(request, report_id):
    """Allow the report owner (or officer/admin) to edit a report."""
    report = get_object_or_404(Report, id=report_id)

    if not (report.reported_by == request.user or is_officer_or_admin(request.user)):
        messages.error(request, "You don't have permission to edit this report.")
        return redirect('reports:detail', report_id=report.id)

    if request.method == 'POST':
        form = ReportForm(request.POST, request.FILES, instance=report)
        if form.is_valid():
            form.save()
            messages.success(request, "Report updated successfully.")
            return redirect('reports:detail', report_id=report.id)
    else:
        form = ReportForm(instance=report)

    return render(request, 'reports/edit_report.html', {'form': form, 'report': report})


@login_required
def delete_report(request, report_id):
    """Allow the report owner (or officer/admin) to delete a report."""
    report = get_object_or_404(Report, id=report_id)

    if not (report.reported_by == request.user or is_officer_or_admin(request.user)):
        messages.error(request, "You don't have permission to delete this report.")
        return redirect('reports:my_reports')

    if request.method == 'POST':
        report.delete()
        messages.success(request, "Report deleted successfully.")
        return redirect('reports:my_reports')

    return render(request, 'reports/confirm_delete.html', {'report': report})


# ------------------------------
# EVIDENCE MANAGEMENT
# ------------------------------
@login_required
def add_evidence(request, report_id):
    """Add evidence to a specific report."""
    report = get_object_or_404(Report, id=report_id)

    if request.method == 'POST':
        form = EvidenceForm(request.POST, request.FILES)
        if form.is_valid():
            evidence = form.save(commit=False)
            evidence.report = report
            evidence.added_by = request.user
            evidence.save()
            messages.success(request, "Evidence added successfully.")
            return redirect('reports:detail', report_id=report.id)
    else:
        form = EvidenceForm()

    return render(request, 'reports/add_evidence.html', {'form': form, 'report': report})


@login_required
def delete_evidence(request, evidence_id):
    """Delete an evidence item."""
    evidence = get_object_or_404(Evidence, id=evidence_id)
    report_id = evidence.report.id

    if not (evidence.added_by == request.user or is_officer_or_admin(request.user)):
        messages.error(request, "You don't have permission to delete this evidence.")
        return redirect('reports:detail', report_id=report_id)

    if request.method == 'POST':
        evidence.delete()
        messages.success(request, "Evidence deleted successfully.")
        return redirect('reports:detail', report_id=report_id)

    return render(request, 'reports/confirm_delete_evidence.html', {'evidence': evidence})


# ------------------------------
# WITNESS MANAGEMENT
# ------------------------------
@login_required
def add_witness(request, report_id):
    """Add a witness to a specific report."""
    report = get_object_or_404(Report, id=report_id)

    if request.method == 'POST':
        form = WitnessForm(request.POST)
        if form.is_valid():
            witness = form.save(commit=False)
            witness.report = report
            witness.added_by = request.user
            witness.save()
            messages.success(request, "Witness added successfully.")
            return redirect('reports:detail', report_id=report.id)
    else:
        form = WitnessForm()

    return render(request, 'reports/add_witness.html', {'form': form, 'report': report})


@login_required
def delete_witness(request, witness_id):
    """Delete a witness from a report."""
    witness = get_object_or_404(Witness, id=witness_id)
    report_id = witness.report.id

    if not (witness.added_by == request.user or is_officer_or_admin(request.user)):
        messages.error(request, "You don't have permission to delete this witness.")
        return redirect('reports:detail', report_id=report_id)

    if request.method == 'POST':
        witness.delete()
        messages.success(request, "Witness deleted successfully.")
        return redirect('reports:detail', report_id=report_id)

    return render(request, 'reports/confirm_delete_witness.html', {'witness': witness})


# ------------------------------
# STATUS & ASSIGNMENT (Officers/Admins)
# ------------------------------
@login_required
@user_passes_test(is_officer_or_admin)
def update_status(request, report_id):
    """Allow officers/admins to update a report's status."""
    report = get_object_or_404(Report, id=report_id)

    if request.method == 'POST':
        form = StatusUpdateForm(request.POST, instance=report)
        if form.is_valid():
            form.save()
            messages.success(request, "Report status updated successfully.")
            return redirect('reports:detail', report_id=report.id)
    else:
        form = StatusUpdateForm(instance=report)

    return render(request, 'reports/update_status.html', {'form': form, 'report': report})


@login_required
@user_passes_test(is_officer_or_admin)
def assign_officer(request, report_id):
    """Allow admins/officers to assign another officer to a report."""
    report = get_object_or_404(Report, id=report_id)

    if request.method == 'POST':
        form = AssignOfficerForm(request.POST, instance=report)
        if form.is_valid():
            form.save()
            messages.success(request, "Officer assigned successfully.")
            return redirect('reports:detail', report_id=report.id)
    else:
        form = AssignOfficerForm(instance=report)

    return render(request, 'reports/assign_officer.html', {'form': form, 'report': report})
