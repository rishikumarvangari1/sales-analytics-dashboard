from django.contrib.auth.decorators import login_required
from django.core.serializers.json import DjangoJSONEncoder
from django.http import JsonResponse
from django.shortcuts import render

from .forms import FilterForm
from .models import Sale
from .views import apply_filters
from .exports.csv_export import export_sales_csv
from .exports.pdf_export import export_sales_pdf
from .services.product_analytics import (
    product_performance,
    regional_performance,
)


def get_user_sales(request):
    sales = Sale.objects.filter(
        dataset__user=request.user, dataset__is_deleted=False
    ).order_by("order_date")

    return apply_filters(sales, FilterForm(request.GET))


@login_required
def download_csv_report(request):
    return export_sales_csv(get_user_sales(request))


@login_required
def download_pdf_report(request):
    return export_sales_pdf(get_user_sales(request))


@login_required
def product_analytics_api(request):
    data = product_performance(get_user_sales(request))
    return JsonResponse(
        {"products": data},
        encoder=DjangoJSONEncoder
    )


@login_required
def regional_analytics_api(request):
    data = regional_performance(get_user_sales(request))
    return JsonResponse(
        {"regions": data},
        encoder=DjangoJSONEncoder
    )
