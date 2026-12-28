from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views.decorators.http import require_POST
from .models import Dataset

@login_required
@require_POST
def rename_dataset(request, dataset_id):
    dataset = get_object_or_404(
        Dataset,
        id=dataset_id,
        user=request.user
    )

    new_name = request.POST.get("file_name", "").strip()

    if not new_name:
        messages.error(request, "Dataset name cannot be empty.")
    elif len(new_name) > 255:
        messages.error(request, "Dataset name must be 255 characters or fewer.")
    else:
        dataset.file_name = new_name
        dataset.save(update_fields=["file_name"])
        messages.success(request, "Dataset renamed successfully.")

    return redirect("search_datasets")
