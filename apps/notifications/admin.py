from django.contrib import admin
from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'recipient_name', 'is_read', 'created_at')
    list_filter = ('is_read', ('created_at', admin.DateFieldListFilter))
    search_fields = ('title', 'message', 'recipient__user__username')
    readonly_fields = ('created_at',)
    
    def recipient_name(self, obj):
        return obj.recipient.user.username if obj.recipient and obj.recipient.user else '-'
    recipient_name.short_description = 'Recipient'