from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .models import Notification

@login_required
def notification_center(request):
    notifications = Notification.objects.filter(user=request.user)[:100]
    unread_count = Notification.objects.filter(user=request.user, is_read=False).count()
    return render(request, "dashboard/notification_center.html", {
        "notifications": notifications,
        "unread_count": unread_count,
    })

@login_required
@require_POST
def mark_notification_read(request, notification_id):
    notification = get_object_or_404(
        Notification, id=notification_id, user=request.user
    )
    notification.is_read = True
    notification.save(update_fields=["is_read"])
    return redirect("notification_center")
