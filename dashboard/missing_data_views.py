from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import render
from .models import Sale

@login_required
def missing_data_analysis(request):
    sales = Sale.objects.filter(dataset__user=request.user, dataset__is_deleted=False)

    fields = {
        "Order ID": "order_id",
        "Product": "product",
        "Category": "category",
        "Region": "region",
        "Order Date": "order_date",
    }

    report = []
    total = sales.count()

    for label, field in fields.items():
        query = Q(**{f"{field}__isnull": True})
        if field != "order_date":
            query |= Q(**{field: ""})
        missing = sales.filter(query).count()

        report.append({
            "field": label,
            "missing": missing,
            "percentage": round(missing * 100 / total, 2) if total else 0,
        })

    return render(
        request,
        "dashboard/missing_data_analysis.html",
        {"report": report, "total_rows": total}
    )
