from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .audit_service import record_activity

@login_required
def user_profile(request):
    record_activity(request.user, 'PROFILE_VIEWED')
    return render(
        request,
        "dashboard/user_profile.html",
        {"profile_user": request.user}
    )
