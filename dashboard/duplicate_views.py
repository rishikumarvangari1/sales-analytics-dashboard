from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum, F, DecimalField
from django.shortcuts import render
from .models import Sale

@login_required
def duplicate_transactions(request):
    money = DecimalField(max_digits=18, decimal_places=2)

    duplicates = (
        Sale.objects.filter(dataset__user=request.user, dataset__is_deleted=False)
        .values("order_id")
        .annotate(
            occurrences=Count("id"),
            revenue=Sum(
                F("quantity") * F("unit_price"),
                output_field=money
            )
        )
        .filter(occurrences__gt=1)
        .order_by("-occurrences")
    )

    return render(
        request,
        "dashboard/duplicate_transactions.html",
        {"duplicates": duplicates}
    )
