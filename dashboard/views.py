import pandas as pd
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db.models import DecimalField, F, Sum
from django.db.models.functions import TruncMonth
from django.http import HttpResponse
from django.shortcuts import redirect, render
from openpyxl import Workbook

from .forms import FilterForm, UploadFileForm
from .models import Dataset, Sale


def apply_filters(sales, filter_form):
    if filter_form.is_valid():
        data = filter_form.cleaned_data
        if data['start']:
            sales = sales.filter(order_date__gte=data['start'])
        if data['end']:
            sales = sales.filter(order_date__lte=data['end'])
        if data['region']:
            sales = sales.filter(region__iexact=data['region'])
        if data['category']:
            sales = sales.filter(category__iexact=data['category'])
    return sales


@login_required
def home(request):
    money = DecimalField(max_digits=14, decimal_places=2)
    revenue_sum = Sum(F('quantity') * F('unit_price'), output_field=money, default=0)
    profit_sum = Sum(F('quantity') * (F('unit_price') - F('cost')), output_field=money, default=0)

    filter_form = FilterForm(request.GET or None)
    sales = apply_filters(Sale.objects.filter(dataset__user=request.user), filter_form)

    # Summary cards
    totals = sales.aggregate(
        revenue=revenue_sum,
        profit=profit_sum,
        units=Sum('quantity', default=0),
    )
    orders = sales.values('order_id').distinct().count()
    totals['avg_order_value'] = totals['revenue'] / orders if orders else 0
    totals['profit_margin'] = totals['profit'] / totals['revenue'] * 100 if totals['revenue'] else 0
    totals['avg_unit_revenue'] = totals['revenue'] / totals['units'] if totals['units'] else 0

    # By region
    by_region = sales.values('region').annotate(total=revenue_sum).order_by('region')
    totals['region_labels'] = [row['region'] for row in by_region]
    totals['region_values'] = [float(row['total']) for row in by_region]
    by_region_profit = sales.values('region').annotate(total=profit_sum).order_by('region')
    totals['profit_region_values'] = [float(row['total']) for row in by_region_profit]

    # By category
    by_category = sales.values('category').annotate(total=revenue_sum).order_by('category')
    totals['category_labels'] = [row['category'] for row in by_category]
    totals['category_values'] = [float(row['total']) for row in by_category]
    by_category_profit = sales.values('category').annotate(total=profit_sum).order_by('category')
    totals['profit_category_values'] = [float(row['total']) for row in by_category_profit]

    # Products
    by_product = sales.values('product').annotate(total=revenue_sum)
    totals['top_products'] = by_product.order_by('-total')[:10]
    totals['bottom_products'] = by_product.order_by('total')[:3]
    totals['units_by_product'] = (
        sales.values('product').annotate(total=Sum('quantity')).order_by('-total')
    )

    # Monthly revenue and profit
    by_month = (
        sales.annotate(month=TruncMonth('order_date'))
        .values('month')
        .annotate(total=revenue_sum)
        .order_by('month')
    )
    months = list(by_month)
    totals['month_labels'] = [row['month'].strftime('%b %Y') for row in months]
    totals['month_values'] = [float(row['total']) for row in months]

    by_month_profit = (
        sales.annotate(month=TruncMonth('order_date'))
        .values('month')
        .annotate(total=profit_sum)
        .order_by('month')
    )
    totals['month_profit_values'] = [float(row['total']) for row in by_month_profit]

    totals['best_month'] = max(months, key=lambda row: row['total'], default=None)
    totals['worst_month'] = min(months, key=lambda row: row['total'], default=None)

    # Month-over-month growth
    growth = None
    if len(months) > 1 and months[-2]['total']:
        growth = (months[-1]['total'] - months[-2]['total']) / months[-2]['total'] * 100
    totals['growth'] = growth

    # Key insights
    insights = []
    if months:
        top_region = max(by_region, key=lambda row: row['total'])
        top_product = totals['top_products'][0]
        insights.append(f"{top_region['region']} earns the most revenue.")
        insights.append(f"{top_product['product']} is the top product by revenue.")
    if growth is not None:
        direction = 'rose' if growth >= 0 else 'fell'
        insights.append(f"Revenue {direction} {abs(growth):.1f}% from the previous month.")
    totals['insights'] = insights

    totals['filter_form'] = filter_form

    target = 500000
    latest_revenue = months[-1]['total'] if months else 0
    totals['target'] = target
    totals['latest_revenue'] = latest_revenue
    totals['latest_month'] = months[-1]['month'] if months else None
    totals['target_percent'] = round(latest_revenue / target * 100, 1)
    totals['target_bar'] = min(totals['target_percent'], 100)

    month_totals = totals['month_values']
    count = len(month_totals)
    forecast = None
    if count >= 3:
        mean_x = (count - 1) / 2
        mean_y = sum(month_totals) / count
        top = sum((i - mean_x) * (value - mean_y) for i, value in enumerate(month_totals))
        bottom = sum((i - mean_x) ** 2 for i in range(count))
        forecast = max(mean_y + (top / bottom) * (count - mean_x), 0)
    totals['forecast'] = forecast

    return render(request, 'dashboard/home.html', totals)


@login_required
def upload_file(request):
    form = UploadFileForm(request.POST or None, request.FILES or None)
    error = None
    columns = ['order_id', 'order_date', 'product', 'category',
               'region', 'quantity', 'unit_price', 'cost']

    if request.method == 'POST' and form.is_valid():
        file = form.cleaned_data['file']
        try:
            df = pd.read_csv(file, dtype={'order_id': str})
            df = df[columns].dropna().drop_duplicates()
            df['order_date'] = pd.to_datetime(df['order_date'], format='%Y-%m-%d', errors='coerce')
            for column in ['quantity', 'unit_price', 'cost']:
                df[column] = pd.to_numeric(df[column], errors='coerce')
            df = df.dropna()
            df = df[(df['quantity'] > 0) & (df['unit_price'] >= 0) & (df['cost'] >= 0)]
        except (KeyError, ValueError):
            error = 'Could not read the file. Check that it is a CSV with the right columns.'
        else:
            dataset = Dataset.objects.create(user=request.user, file_name=file.name)
            Sale.objects.bulk_create(
                [Sale(dataset=dataset, **row) for row in df.to_dict('records')]
            )
            return redirect('home')

    return render(request, 'dashboard/upload.html', {'form': form, 'error': error})


def register(request):
    form = UserCreationForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('home')

    return render(request, 'dashboard/register.html', {'form': form})


@login_required
def export_excel(request):
    sales = Sale.objects.filter(dataset__user=request.user).order_by('order_date')
    sales = apply_filters(sales, FilterForm(request.GET))

    wb = Workbook()
    ws = wb.active
    ws.title = 'Sales'
    ws.append(['Order ID', 'Date', 'Product', 'Category', 'Region',
               'Quantity', 'Unit Price', 'Cost'])

    for sale in sales:
        ws.append([sale.order_id, sale.order_date, sale.product, sale.category,
                   sale.region, sale.quantity, sale.unit_price, sale.cost])
        for cell in ws[ws.max_row]:
            if cell.data_type == 'f':
                cell.data_type = 's'

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename="sales_report.xlsx"'
    wb.save(response)
    return response