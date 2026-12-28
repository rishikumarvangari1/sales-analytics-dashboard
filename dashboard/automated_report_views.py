import csv
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, F, DecimalField, ExpressionWrapper
from django.db.models.functions import TruncMonth
from django.http import HttpResponse
from django.shortcuts import render
from .models import Sale

@login_required
def automated_report(request):
    revenue = ExpressionWrapper(
        F("quantity") * F("unit_price"),
        output_field=DecimalField(max_digits=18, decimal_places=2)
    )
    rows = (
        Sale.objects.filter(dataset__user=request.user, dataset__is_deleted=False)
        .annotate(month=TruncMonth("order_date"))
        .values("month")
        .annotate(
            revenue=Sum(revenue),
            units=Sum("quantity"),
            transactions=Count("id"),
        )
        .order_by("month")
    )
    if request.GET.get("download") == "csv":
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="monthly_sales_report.csv"'
        writer = csv.writer(response)
        writer.writerow(["Month", "Revenue", "Units Sold", "Transactions"])
        for row in rows:
            writer.writerow([
                row["month"].strftime("%Y-%m") if row["month"] else "",
                row["revenue"] or 0,
                row["units"] or 0,
                row["transactions"] or 0,
            ])
        return response
    return render(request, "dashboard/automated_report.html", {"rows": rows})
