from django.db.models import Sum, F, DecimalField

def product_performance(sales):
    money = DecimalField(max_digits=18, decimal_places=2)

    return list(
        sales.values("product", "category")
        .annotate(
            units_sold=Sum("quantity"),
            revenue=Sum(
                F("quantity") * F("unit_price"),
                output_field=money
            ),
            profit=Sum(
                F("quantity") * (F("unit_price") - F("cost")),
                output_field=money
            )
        )
        .order_by("-revenue")
    )


def regional_performance(sales):
    money = DecimalField(max_digits=18, decimal_places=2)

    return list(
        sales.values("region")
        .annotate(
            units_sold=Sum("quantity"),
            revenue=Sum(
                F("quantity") * F("unit_price"),
                output_field=money
            ),
            profit=Sum(
                F("quantity") * (F("unit_price") - F("cost")),
                output_field=money
            )
        )
        .order_by("-revenue")
    )
