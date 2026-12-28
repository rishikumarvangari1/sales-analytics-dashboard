from decimal import Decimal, InvalidOperation
from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, F, DecimalField
from django.shortcuts import render, redirect

from .models import Sale, SalesTarget


@login_required
def sales_targets(request):
    if request.method == "POST":
        try:
            year = int(request.POST.get("year", ""))
            month = int(request.POST.get("month", ""))
            amount = Decimal(request.POST.get("target_amount", ""))

            if not 2000 <= year <= 2100:
                raise ValueError("Enter a valid year.")

            if not 1 <= month <= 12:
                raise ValueError("Enter a month between 1 and 12.")

            if not amount.is_finite() or amount <= 0:
                raise ValueError("Target must be greater than zero.")

            SalesTarget.objects.update_or_create(
                user=request.user,
                year=year,
                month=month,
                defaults={"target_amount": amount}
            )

            messages.success(request, "Monthly sales target saved.")

        except (ValueError, InvalidOperation):
            messages.error(request, "Please enter valid target details.")

        return redirect("sales_targets")

    targets = SalesTarget.objects.filter(user=request.user)

    money = DecimalField(max_digits=18, decimal_places=2)

    results = []

    for target in targets:
        actual = Sale.objects.filter(
            dataset__user=request.user, dataset__is_deleted=False,
            order_date__year=target.year,
            order_date__month=target.month
        ).aggregate(
            revenue=Sum(
                F("quantity") * F("unit_price"),
                output_field=money,
                default=Decimal("0")
            )
        )["revenue"] or Decimal("0")

        percentage = (
            actual / target.target_amount * 100
        )

        results.append({
            "target": target,
            "actual": actual,
            "percentage": round(float(percentage), 2),
            "remaining": max(target.target_amount - actual, Decimal("0")),
            "achieved": actual >= target.target_amount
        })

    return render(
        request,
        "dashboard/sales_targets.html",
        {
            "results": results,
            "current_year": date.today().year,
            "current_month": date.today().month
        }
    )
