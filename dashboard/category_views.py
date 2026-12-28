from django.contrib.auth.decorators import login_required
from django.db.models import Sum, F, DecimalField
from django.shortcuts import render

from .models import Sale


@login_required
def category_performance(request):
    sales = Sale.objects.filter(dataset__user=request.user, dataset__is_deleted=False)

    money = DecimalField(max_digits=18, decimal_places=2)

    categories = sales.values("category").annotate(
        revenue=Sum(
            F("quantity") * F("unit_price"),
            output_field=money
        ),
        profit=Sum(
            F("quantity") * (F("unit_price") - F("cost")),
            output_field=money
        ),
        units_sold=Sum("quantity")
    ).order_by("-revenue")

    return render(
        request,
        "dashboard/category_performance.html",
        {"categories": categories}
    )
