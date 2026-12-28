from django.contrib.auth.decorators import login_required
from django.db.models import Sum, F, DecimalField, ExpressionWrapper
from django.shortcuts import render
from .models import Sale

@login_required
def regional_sales_comparison(request):
    money = DecimalField(max_digits=18, decimal_places=2)

    profit_expression = ExpressionWrapper(
        F("quantity") * (F("unit_price") - F("cost")),
        output_field=money
    )

    regions = (
        Sale.objects.filter(dataset__user=request.user, dataset__is_deleted=False)
        .values("region")
        .annotate(
            revenue=Sum(
                F("quantity") * F("unit_price"),
                output_field=money
            ),
            total_cost=Sum(
                F("quantity") * F("cost"),
                output_field=money
            ),
            profit=Sum(profit_expression, output_field=money),
            units_sold=Sum("quantity"),
        )
        .order_by("-revenue")
    )

    return render(
        request,
        "dashboard/regional_sales_comparison.html",
        {"regions": regions}
    )
