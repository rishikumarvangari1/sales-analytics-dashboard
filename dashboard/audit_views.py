from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render
from .models import Dataset

@login_required
@user_passes_test(lambda user: user.is_staff)
def audit_log_view(request):
    return render(
        request,
        "dashboard/audit_logs.html",
        {"message": "Audit events are written to the application log."}
    )
