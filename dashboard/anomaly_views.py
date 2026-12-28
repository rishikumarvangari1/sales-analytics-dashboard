from collections import defaultdict
from statistics import mean, stdev

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import Sale


@login_required
def sales_anomaly_detection(request):
    rows = Sale.objects.filter(
        dataset__user=request.user,
        dataset__is_deleted=False
    ).values_list("order_date", "quantity", "unit_price")

    daily_sales = defaultdict(float)

    for order_date, quantity, unit_price in rows:
        daily_sales[order_date] += float(quantity * unit_price)

    values = list(daily_sales.values())
    average = mean(values) if values else 0
    deviation = stdev(values) if len(values) > 1 else 0

    anomalies = []
    for day, revenue in sorted(daily_sales.items()):
        score = (revenue - average) / deviation if deviation else 0
        if deviation and abs(score) >= 2:
            anomalies.append({
                "date": day,
                "revenue": round(revenue, 2),
                "average": round(average, 2),
                "score": round(score, 2),
                "kind": "Unusually high" if score > 0 else "Unusually low",
            })

    return render(request, "dashboard/sales_anomalies.html", {
        "anomalies": anomalies,
        "average": round(average, 2),
        "days_analyzed": len(daily_sales),
    })
