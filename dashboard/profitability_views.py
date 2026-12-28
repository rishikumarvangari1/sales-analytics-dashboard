from django.contrib.auth.decorators import login_required
from django.db.models import Sum, F, DecimalField, ExpressionWrapper
from django.shortcuts import render
from .models import Sale

@login_required
def profitability_analysis(request):
    money = DecimalField(max_digits=18, decimal_places=2)

    profit_expression = ExpressionWrapper(
        F("quantity") * (F("unit_price") - F("cost")),
        output_field=money
    )

    products = (
        Sale.objects.filter(dataset__user=request.user, dataset__is_deleted=False)
        .values("product", "category")
        .annotate(
            revenue=Sum(F("quantity") * F("unit_price"), output_field=money),
            total_cost=Sum(F("quantity") * F("cost"), output_field=money),
            profit=Sum(profit_expression, output_field=money),
        )
        .order_by("-profit")
    )

    return render(
        request,
        "dashboard/profitability_analysis.html",
        {"products": products}
    )
