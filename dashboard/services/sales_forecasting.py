from django.db.models import Sum, F, DecimalField
from django.db.models.functions import TruncMonth


def monthly_sales_forecast(sales, periods=3):
    monthly = list(
        sales.annotate(month=TruncMonth("order_date"))
        .values("month")
        .annotate(revenue=Sum(F("quantity") * F("unit_price"), output_field=DecimalField(max_digits=18, decimal_places=2)))
        .order_by("month")
    )

    values = [float(row["revenue"] or 0) for row in monthly]

    if len(values) < 3:
        return {
            "forecast": [],
            "message": "At least three months of sales data are required."
        }

    n = len(values)
    mean_x = (n - 1) / 2
    mean_y = sum(values) / n
    denominator = sum((i - mean_x) ** 2 for i in range(n))

    slope = (
        sum((i - mean_x) * (value - mean_y)
            for i, value in enumerate(values)) / denominator
    )

    forecasts = [
        max(0, mean_y + slope * (n + i - mean_x))
        for i in range(periods)
    ]

    return {
        "forecast": forecasts,
        "method": "Linear trend",
        "historical_months": n
    }
