from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import CaseReport, Investigation, SuspectInformation, InvestigationNote
from .forms import InvestigationForm, InvestigationNoteForm, SuspectInformationForm

# ------------------------------
# Dashboard
# ------------------------------
@login_required
def le_dashboard(request):
    """Display the main law enforcement dashboard."""
    total_cases = CaseReport.objects.count()
    my_investigations = Investigation.objects.filter(officer=request.user)
    context = {
        'total_cases': total_cases,
        'my_investigations': my_investigations,
    }
    return render(request, 'law_enforcement/dashboard.html', context)


# ------------------------------
# Case Management
# ------------------------------
@login_required
def case_list(request):
    """List all case reports."""
    cases = CaseReport.objects.all().order_by('-created_at')
    return render(request, 'law_enforcement/case_list.html', {'cases': cases})


@login_required
def case_detail(request, report_id):
    """View details of a single case."""
    case = get_object_or_404(CaseReport, id=report_id)
    investigations = Investigation.objects.filter(case=case)
    return render(request, 'law_enforcement/case_detail.html', {
        'case': case,
        'investigations': investigations
    })


@login_required
def my_cases(request):
    """Show cases assigned to the current officer."""
    investigations = Investigation.objects.filter(officer=request.user)
    return render(request, 'law_enforcement/my_cases.html', {
        'investigations': investigations
    })


# ------------------------------
# Investigation
# ------------------------------
@login_required
def create_investigation(request, report_id):
    """Create a new investigation linked to a specific report."""
    case = get_object_or_404(CaseReport, id=report_id)

    if request.method == 'POST':
        form = InvestigationForm(request.POST)
        if form.is_valid():
            investigation = form.save(commit=False)
            investigation.case = case
            investigation.officer = request.user
            investigation.save()
            messages.success(request, "Investigation created successfully.")
            return redirect('law_enforcement:investigation_detail', investigation_id=investigation.id)
    else:
        form = InvestigationForm()

    return render(request, 'law_enforcement/investigation_form.html', {
        'form': form,
        'case': case,
    })


@login_required
def investigation_detail(request, investigation_id):
    """Display investigation details, notes, and SuspectInformations."""
    investigation = get_object_or_404(Investigation, id=investigation_id)
    notes = InvestigationNote.objects.filter(investigation=investigation).order_by('-created_at')
    suspects = SuspectInformation.objects.filter(investigation=investigation)

    return render(request, 'law_enforcement/investigation_detail.html', {
        'investigation': investigation,
        'notes': notes,
        'suspects': suspects
    })


@login_required
def update_investigation(request, investigation_id):
    """Update an existing investigation record."""
    investigation = get_object_or_404(Investigation, id=investigation_id)

    if request.method == 'POST':
        form = InvestigationForm(request.POST, instance=investigation)
        if form.is_valid():
            form.save()
            messages.success(request, "Investigation updated successfully.")
            return redirect('law_enforcement:investigation_detail', investigation_id=investigation.id)
    else:
        form = InvestigationForm(instance=investigation)

    return render(request, 'law_enforcement/investigation_form.html', {'form': form})


@login_required
def add_investigation_note(request, investigation_id):
    """Add a note to an existing investigation."""
    investigation = get_object_or_404(Investigation, id=investigation_id)

    if request.method == 'POST':
        form = InvestigationNoteForm(request.POST)
        if form.is_valid():
            note = form.save(commit=False)
            note.investigation = investigation
            note.officer = request.user
            note.save()
            messages.success(request, "Note added successfully.")
            return redirect('law_enforcement:investigation_detail', investigation_id=investigation.id)
    else:
        form = InvestigationNoteForm()

    return render(request, 'law_enforcement/add_note.html', {'form': form})


# ------------------------------
# Suspect Management
# ------------------------------
@login_required
def add_suspect(request, investigation_id):
    """Add a suspect to a specific investigation."""
    investigation = get_object_or_404(Investigation, id=investigation_id)

    if request.method == 'POST':
        form = SuspectForm(request.POST)
        if form.is_valid():
            suspect = form.save(commit=False)
            suspect.investigation = investigation
            suspect.save()
            messages.success(request, "Suspect added successfully.")
            return redirect('law_enforcement:investigation_detail', investigation_id=investigation.id)
    else:
        form = SuspectForm()

    return render(request, 'law_enforcement/suspect_form.html', {
        'form': form,
        'investigation': investigation
    })


@login_required
def update_suspect(request, suspect_id):
    """Update suspect details."""
    suspect = get_object_or_404(SuspectInformation, id=suspect_id)

    if request.method == 'POST':
        form = SuspectForm(request.POST, instance=suspect)
        if form.is_valid():
            form.save()
            messages.success(request, "Suspect updated successfully.")
            return redirect('law_enforcement:investigation_detail', investigation_id=suspect.investigation.id)
    else:
        form = SuspectForm(instance=suspect)

    return render(request, 'law_enforcement/suspect_form.html', {'form': form})
