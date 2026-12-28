from datetime import date
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, F, DecimalField, ExpressionWrapper
from django.db.models.functions import TruncMonth
from django.shortcuts import render
from .models import Sale

@login_required
def sales_forecast(request):
    revenue = ExpressionWrapper(
        F("quantity") * F("unit_price"),
        output_field=DecimalField(max_digits=18, decimal_places=2)
    )
    monthly = list(
        Sale.objects.filter(dataset__user=request.user, dataset__is_deleted=False)
        .annotate(month=TruncMonth("order_date"))
        .values("month")
        .annotate(total=Sum(revenue))
        .order_by("month")
    )

    values = [float(row["total"] or 0) for row in monthly]
    forecast = []
    if values:
        n = len(values)
        mean_x = (n - 1) / 2
        mean_y = sum(values) / n
        denominator = sum((i - mean_x) ** 2 for i in range(n))
        slope = (
            sum((i - mean_x) * (v - mean_y) for i, v in enumerate(values)) / denominator
            if denominator else 0
        )
        for step in range(1, 4):
            predicted = max(0, mean_y + slope * ((n - 1 + step) - mean_x))
            forecast.append({
                "month_number": step,
                "amount": round(predicted, 2)
            })

    return render(request, "dashboard/sales_forecast.html", {
        "monthly": monthly,
        "forecast": forecast,
        "has_data": bool(values),
    })
