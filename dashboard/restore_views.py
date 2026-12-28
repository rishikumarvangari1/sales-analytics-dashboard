from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.utils import timezone
from .models import Dataset

@login_required
def deleted_datasets(request):
    items = Dataset.objects.filter(user=request.user, is_deleted=True)
    return render(request, "dashboard/deleted_datasets.html", {"datasets": items})

@login_required
@require_POST
def restore_dataset(request, dataset_id):
    item = get_object_or_404(
        Dataset, id=dataset_id, user=request.user, is_deleted=True
    )
    item.is_deleted = False
    item.deleted_at = None
    item.save(update_fields=["is_deleted", "deleted_at"])
    messages.success(request, "Dataset restored successfully.")
    return redirect("deleted_datasets")

@login_required
@require_POST
def soft_delete_dataset(request, dataset_id):
    item = get_object_or_404(
        Dataset, id=dataset_id, user=request.user, is_deleted=False
    )
    item.is_deleted = True
    item.deleted_at = timezone.now()
    item.save(update_fields=["is_deleted", "deleted_at"])
    messages.success(request, "Dataset moved to deleted datasets.")
    return redirect("history")
