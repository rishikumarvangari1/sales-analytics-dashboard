from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum, F, DecimalField
from django.shortcuts import render
from .models import Sale

@login_required
def order_analytics(request):
    money = DecimalField(max_digits=18, decimal_places=2)

    orders = (
        Sale.objects.filter(dataset__user=request.user, dataset__is_deleted=False)
        .values("order_id")
        .annotate(
            item_count=Count("id"),
            units=Sum("quantity"),
            order_value=Sum(
                F("quantity") * F("unit_price"),
                output_field=money
            )
        )
        .order_by("-order_value")
    )

    stats = {
        "total_orders": orders.count(),
        "total_units": sum(item["units"] or 0 for item in orders),
        "total_revenue": sum(
            (item["order_value"] or 0) for item in orders
        ),
    }

    return render(
        request,
        "dashboard/order_analytics.html",
        {"orders": orders[:200], "stats": stats}
    )
