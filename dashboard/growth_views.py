from django.contrib.auth.decorators import login_required
from django.db.models import Sum, F, DecimalField
from django.db.models.functions import TruncMonth
from django.shortcuts import render
from decimal import Decimal

from .models import Sale


@login_required
def sales_growth(request):
    sales = Sale.objects.filter(dataset__user=request.user, dataset__is_deleted=False)

    monthly = list(
        sales.annotate(month=TruncMonth("order_date"))
        .values("month")
        .annotate(
            revenue=Sum(
                F("quantity") * F("unit_price"),
                output_field=DecimalField(max_digits=18, decimal_places=2)
            )
        )
        .order_by("month")
    )

    results = []

    for index, item in enumerate(monthly):
        current = item["revenue"] or Decimal("0")

        if index == 0:
            previous = None
            growth = None
        else:
            previous = monthly[index - 1]["revenue"] or Decimal("0")

            if previous > 0:
                growth = round(
                    float((current - previous) / previous * 100), 2
                )
            else:
                growth = None

        results.append({
            "month": item["month"],
            "revenue": current,
            "previous": previous,
            "growth": growth,
        })

    return render(
        request,
        "dashboard/sales_growth.html",
        {"growth_data": results}
    )
