from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, F, DecimalField, ExpressionWrapper
from django.shortcuts import render
from .models import Sale

@login_required
def customer_analytics(request):
    revenue = ExpressionWrapper(
        F("quantity") * F("unit_price"),
        output_field=DecimalField(max_digits=18, decimal_places=2)
    )
    sales = Sale.objects.filter(dataset__user=request.user, dataset__is_deleted=False)
    customers = (
        sales.values("order_id")
        .annotate(
            orders=Count("id"),
            units=Sum("quantity"),
            revenue=Sum(revenue),
        )
        .order_by("-revenue")[:50]
    )
    totals = sales.aggregate(
        orders=Count("order_id", distinct=True),
        units=Sum("quantity"),
        revenue=Sum(revenue),
    )
    return render(request, "dashboard/customer_analytics.html", {
        "customers": customers,
        "total_orders": totals["orders"] or 0,
        "total_units": totals["units"] or 0,
        "total_revenue": totals["revenue"] or 0,
    })
