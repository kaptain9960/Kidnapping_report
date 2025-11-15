from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from apps.notifications.models import Notification
from apps.accounts.models import UserProfile


@login_required
def notification_list(request):
    """List notifications for the logged-in user."""
    # request.user IS the UserProfile since UserProfile extends AbstractUser
    notifications = Notification.objects.filter(recipient=request.user).order_by('-created_at')
    
    # Calculate statistics
    total_notifications = notifications.count()
    unread_count = notifications.filter(is_read=False).count()
    read_count = total_notifications - unread_count
    
    context = {
        'notifications': notifications,
        'unread_count': unread_count,
        'read_count': read_count,
        'total_count': total_notifications,
    }
    
    return render(
        request,
        'notifications/notification_list.html',
        context
    )


@login_required
def mark_as_read(request, notification_id):
    """Mark a specific notification as read."""
    notification = get_object_or_404(Notification, id=notification_id, recipient=request.user)
    
    notification.is_read = True
    notification.save()
    
    messages.success(request, "Notification marked as read.")
    return redirect('notifications:list')


@login_required
def mark_all_as_read(request):
    """Mark all notifications as read for the current user."""
    Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
    
    messages.success(request, "All notifications marked as read.")
    return redirect('notifications:list')


@login_required
def delete_notification(request, notification_id):
    """Delete a specific notification."""
    notification = get_object_or_404(Notification, id=notification_id, recipient=request.user)
    
    notification.delete()
    messages.success(request, "Notification deleted successfully.")
    return redirect('notifications:list')
