from django.contrib.auth.decorators import login_required
from django.db.models import Sum, F, DecimalField, Avg
from django.shortcuts import render
from .models import Sale

@login_required
def high_value_transactions(request):
    money = DecimalField(max_digits=18, decimal_places=2)

    sales = (
        Sale.objects.filter(dataset__user=request.user, dataset__is_deleted=False)
        .annotate(
            transaction_value=F("quantity") * F("unit_price")
        )
    )

    average = sales.aggregate(
        average=Avg("transaction_value")
    )["average"] or 0

    transactions = (
        sales.filter(transaction_value__gt=average)
        .select_related("dataset")
        .order_by("-transaction_value")[:200]
    )

    return render(
        request,
        "dashboard/high_value_transactions.html",
        {
            "transactions": transactions,
            "average_value": average,
        }
    )
