from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, F, DecimalField
from django.db.models.functions import TruncYear
from django.shortcuts import render
from .models import Sale

@login_required
def yearly_sales_trends(request):
    money = DecimalField(max_digits=18, decimal_places=2)

    trends = (
        Sale.objects.filter(dataset__user=request.user, dataset__is_deleted=False)
        .annotate(year=TruncYear("order_date"))
        .values("year")
        .annotate(
            revenue=Sum(
                F("quantity") * F("unit_price"),
                output_field=money
            ),
            units=Sum("quantity"),
            orders=Count("order_id", distinct=True),
        )
        .order_by("year")
    )

    return render(
        request,
        "dashboard/yearly_sales_trends.html",
        {"trends": trends}
    )
