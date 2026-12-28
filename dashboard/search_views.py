from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import Dataset

@login_required
def search_datasets(request):
    query = request.GET.get("q", "").strip()

    datasets = Dataset.objects.filter(user=request.user)

    if query:
        datasets = datasets.filter(file_name__icontains=query)

    return render(
        request,
        "dashboard/search_datasets.html",
        {"datasets": datasets, "query": query}
    )
