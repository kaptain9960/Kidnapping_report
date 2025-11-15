from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.db.models import Count, Q
from django.db.models.functions import TruncMonth
from apps.reports.models import KidnappingReport
from datetime import datetime, timedelta

@login_required
def analytics_dashboard(request):
    """Main analytics dashboard"""
    if not (request.user.profile.is_officer() or request.user.profile.is_admin()):
        return HttpResponseForbidden("Access restricted to authorized personnel.")
    
    # Overall statistics
    total_reports = KidnappingReport.objects.count()
    
    # Status breakdown
    status_stats = KidnappingReport.objects.values('status').annotate(
        count=Count('id')
    ).order_by('status')
    
    # Priority breakdown
    priority_stats = KidnappingReport.objects.values('priority').annotate(
        count=Count('id')
    ).order_by('priority')
    
    # Monthly trends (last 12 months)
    twelve_months_ago = datetime.now() - timedelta(days=365)
    monthly_stats = KidnappingReport.objects.filter(
        created_at__gte=twelve_months_ago
    ).annotate(
        month=TruncMonth('created_at')
    ).values('month').annotate(
        count=Count('id')
    ).order_by('month')
    
    # Gender statistics
    gender_stats = KidnappingReport.objects.values('victim_gender').annotate(
        count=Count('id')
    )
    
    # Age group statistics
    age_groups = {
        'Children (0-12)': KidnappingReport.objects.filter(victim_age__lte=12).count(),
        'Teenagers (13-19)': KidnappingReport.objects.filter(victim_age__gte=13, victim_age__lte=19).count(),
        'Adults (20-59)': KidnappingReport.objects.filter(victim_age__gte=20, victim_age__lte=59).count(),
        'Seniors (60+)': KidnappingReport.objects.filter(victim_age__gte=60).count(),
    }
    
    # Response time statistics
    resolved_cases = KidnappingReport.objects.filter(status='resolved', resolved_at__isnull=False)
    if resolved_cases.exists():
        avg_resolution_time = sum([
            (case.resolved_at - case.created_at).days 
            for case in resolved_cases
        ]) / resolved_cases.count()
    else:
        avg_resolution_time = 0
    
    # Location statistics (top 10 cities)
    location_stats = KidnappingReport.objects.values('incident_city').annotate(
        count=Count('id')
    ).order_by('-count')[:10]
    
    context = {
        'total_reports': total_reports,
        'status_stats': status_stats,
        'priority_stats': priority_stats,
        'monthly_stats': monthly_stats,
        'gender_stats': gender_stats,
        'age_groups': age_groups,
        'avg_resolution_time': round(avg_resolution_time, 1),
        'location_stats': location_stats,
        'pending_count': KidnappingReport.objects.filter(status='pending').count(),
        'investigating_count': KidnappingReport.objects.filter(status='investigating').count(),
        'resolved_count': KidnappingReport.objects.filter(status='resolved').count(),
    }
    
    return render(request, 'analytics/dashboard.html', context)


@login_required
def statistics(request):
    """Detailed statistics page"""
    if not (request.user.profile.is_officer() or request.user.profile.is_admin()):
        return HttpResponseForbidden("Access restricted to authorized personnel.")
    
    # Additional detailed statistics can be added here
    return render(request, 'analytics/statistics.html')