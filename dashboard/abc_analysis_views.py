from collections import defaultdict
from decimal import Decimal

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import Sale


@login_required
def abc_product_analysis(request):
    sales = Sale.objects.filter(
        dataset__user=request.user,
        dataset__is_deleted=False
    ).values_list("product", "quantity", "unit_price")

    revenue = defaultdict(Decimal)

    for product, quantity, unit_price in sales:
        revenue[product] += Decimal(quantity) * unit_price

    total = sum(revenue.values(), Decimal("0"))
    cumulative = Decimal("0")
    results = []

    for product, amount in sorted(
        revenue.items(), key=lambda item: item[1], reverse=True
    ):
        cumulative += amount
        percentage = cumulative / total * 100 if total else Decimal("0")

        if percentage <= 80:
            category = "A"
        elif percentage <= 95:
            category = "B"
        else:
            category = "C"

        results.append({
            "product": product,
            "revenue": round(amount, 2),
            "percentage": round(amount / total * 100, 2) if total else 0,
            "cumulative": round(percentage, 2),
            "category": category,
        })

    return render(request, "dashboard/abc_product_analysis.html", {
        "results": results,
        "total_revenue": round(total, 2),
        "product_count": len(results),
    })
