from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Avg
from django.shortcuts import render
from .models import Dataset

@login_required
def dataset_statistics(request):
    datasets = Dataset.objects.filter(user=request.user)

    stats = datasets.aggregate(
        total_datasets=Count("id"),
        total_rows=Sum("total_rows"),
        removed_rows=Sum("removed_rows"),
        average_rows=Avg("total_rows"),
    )

    return render(
        request,
        "dashboard/dataset_statistics.html",
        {"stats": stats, "datasets": datasets}
    )
