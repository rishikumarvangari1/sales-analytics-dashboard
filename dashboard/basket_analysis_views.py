from collections import Counter, defaultdict
from itertools import combinations

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import Sale


@login_required
def product_basket_analysis(request):
    rows = Sale.objects.filter(
        dataset__user=request.user,
        dataset__is_deleted=False
    ).values_list("dataset_id", "order_id", "product")

    orders = defaultdict(set)

    for dataset_id, order_id, product in rows:
        if product:
            orders[(dataset_id, order_id)].add(product.strip())

    pair_counts = Counter()

    for products in orders.values():
        for pair in combinations(sorted(products), 2):
            pair_counts[pair] += 1

    results = [
        {"product_a": pair[0], "product_b": pair[1], "orders": count}
        for pair, count in pair_counts.most_common(50)
    ]

    return render(request, "dashboard/product_basket_analysis.html", {
        "results": results,
        "total_orders": len(orders),
        "total_pairs": sum(pair_counts.values()),
    })
