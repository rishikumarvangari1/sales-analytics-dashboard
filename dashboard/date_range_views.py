from datetime import date, timedelta
from decimal import Decimal
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, F, DecimalField, ExpressionWrapper
from django.shortcuts import render
from .models import Sale

@login_required
def date_range_report(request):
    today = date.today()
    preset = request.GET.get("preset", "30")
    start_text = request.GET.get("start", "")
    end_text = request.GET.get("end", "")
    presets = {
        "7": today - timedelta(days=6),
        "30": today - timedelta(days=29),
        "90": today - timedelta(days=89),
        "month": today.replace(day=1),
        "year": today.replace(month=1, day=1),
    }
    start = presets.get(preset, presets["30"])
    end = today

    try:
        if start_text:
            start = date.fromisoformat(start_text)
        if end_text:
            end = date.fromisoformat(end_text)
    except ValueError:
        start, end = presets["30"], today

    if start > end:
        start, end = end, start

    sales = Sale.objects.filter(
        dataset__user=request.user, dataset__is_deleted=False,
        order_date__range=(start, end)
    )
    revenue_expression = ExpressionWrapper(
        F("quantity") * F("unit_price"),
        output_field=DecimalField(max_digits=18, decimal_places=2)
    )
    totals = sales.aggregate(
        revenue=Sum(revenue_expression),
        units=Sum("quantity"),
        transactions=Sum("id")
    )
    return render(request, "dashboard/date_range_report.html", {
        "start": start,
        "end": end,
        "preset": preset,
        "revenue": totals["revenue"] or Decimal("0.00"),
        "units": totals["units"] or 0,
        "transactions": sales.count(),
    })
