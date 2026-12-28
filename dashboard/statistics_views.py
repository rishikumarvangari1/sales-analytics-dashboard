from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Avg
from django.shortcuts import render

from .models import Dataset


@login_required
def dataset_statistics(request):
    datasets = Dataset.objects.filter(user=request.user)

    stats = {
        "total_datasets": datasets.count(),
        "total_rows": datasets.aggregate(value=Sum("total_rows"))["value"] or 0,
        "removed_rows": datasets.aggregate(value=Sum("removed_rows"))["value"] or 0,
        "average_rows": datasets.aggregate(value=Avg("total_rows"))["value"] or 0,
    }

    return render(
        request,
        "dashboard/dataset_statistics.html",
        {"stats": stats, "datasets": datasets}
    )
