import json
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .models import SavedDashboardFilter

@login_required
def saved_filters(request):
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        raw_filters = request.POST.get("filters", "{}")
        if not name:
            messages.error(request, "Enter a filter name.")
        else:
            try:
                filters = json.loads(raw_filters)
                if not isinstance(filters, dict):
                    raise ValueError("Filters must be a JSON object.")
                SavedDashboardFilter.objects.update_or_create(
                    user=request.user,
                    name=name,
                    defaults={"filters": filters},
                )
                messages.success(request, "Dashboard filter saved.")
            except (ValueError, json.JSONDecodeError):
                messages.error(request, "Enter valid JSON filter data.")
        return redirect("saved_filters")

    return render(request, "dashboard/saved_filters.html", {
        "saved_filters": SavedDashboardFilter.objects.filter(user=request.user)
    })

@login_required
@require_POST
def delete_saved_filter(request, filter_id):
    saved_filter = get_object_or_404(
        SavedDashboardFilter, id=filter_id, user=request.user
    )
    saved_filter.delete()
    messages.success(request, "Saved filter deleted.")
    return redirect("saved_filters")
