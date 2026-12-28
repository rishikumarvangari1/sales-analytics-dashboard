from decimal import Decimal, InvalidOperation

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import Sale


@login_required
def profit_what_if(request):
    sales = Sale.objects.filter(
        dataset__user=request.user,
        dataset__is_deleted=False
    )

    try:
        price_change = Decimal(request.GET.get("price_change", "0"))
        cost_change = Decimal(request.GET.get("cost_change", "0"))

        if not price_change.is_finite() or not cost_change.is_finite():
            raise InvalidOperation

        if not Decimal("-100") <= price_change <= Decimal("500"):
            raise InvalidOperation

        if not Decimal("-100") <= cost_change <= Decimal("500"):
            raise InvalidOperation

    except (InvalidOperation, ValueError):
        price_change = Decimal("0")
        cost_change = Decimal("0")

    original_revenue = Decimal("0")
    original_cost = Decimal("0")
    simulated_revenue = Decimal("0")
    simulated_cost = Decimal("0")

    for sale in sales.iterator():
        quantity = Decimal(sale.quantity)
        revenue = quantity * sale.unit_price
        cost = quantity * sale.cost

        new_price = sale.unit_price * (
            Decimal("1") + price_change / Decimal("100")
        )
        new_cost = sale.cost * (
            Decimal("1") + cost_change / Decimal("100")
        )

        original_revenue += revenue
        original_cost += cost
        simulated_revenue += quantity * new_price
        simulated_cost += quantity * new_cost

    original_profit = original_revenue - original_cost
    simulated_profit = simulated_revenue - simulated_cost

    return render(request, "dashboard/profit_what_if.html", {
        "price_change": price_change,
        "cost_change": cost_change,
        "original_profit": original_profit.quantize(Decimal("0.01")),
        "simulated_profit": simulated_profit.quantize(Decimal("0.01")),
        "profit_difference": (simulated_profit - original_profit).quantize(Decimal("0.01")),
        "original_revenue": original_revenue.quantize(Decimal("0.01")),
        "simulated_revenue": simulated_revenue.quantize(Decimal("0.01")),
    })
