from django.contrib.auth.decorators import login_required
from django.db.models import Sum, F, DecimalField, Count
from decimal import Decimal
from django.shortcuts import render

from .models import Sale


@login_required
def low_performing_products(request):
    sales = Sale.objects.filter(dataset__user=request.user, dataset__is_deleted=False)

    money = DecimalField(max_digits=18, decimal_places=2)

    products = list(
        sales.values("product", "category")
        .annotate(
            revenue=Sum(
                F("quantity") * F("unit_price"),
                output_field=money
            ),
            units_sold=Sum("quantity"),
            order_count=Count("id")
        )
        .order_by("revenue")
    )

    if products:
        average = sum(
            (item["revenue"] or 0) for item in products
        ) / len(products)

        threshold = average * Decimal("0.5")

        alerts = [
            item for item in products
            if (item["revenue"] or 0) < threshold
        ]
    else:
        average = 0
        alerts = []

    return render(
        request,
        "dashboard/low_performing_products.html",
        {
            "alerts": alerts,
            "average_revenue": average,
            "total_products": len(products),
        }
    )
