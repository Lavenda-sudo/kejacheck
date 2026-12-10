from .models import AdminNotification


def admin_notifications(request):
    if request.user.is_authenticated and (request.user.is_superuser or request.user.is_staff):
        unread_count = AdminNotification.objects.filter(is_read=False).count()
        return {'unread_notifications_count': unread_count}
    return {'unread_notifications_count': 0}