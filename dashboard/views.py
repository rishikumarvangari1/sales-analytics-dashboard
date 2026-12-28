
import pandas as pd

from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction
from django.db.models import Count, DecimalField, F, Sum
from django.db.models.functions import TruncMonth
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from decimal import Decimal
from openpyxl import Workbook

from .forms import FilterForm, UploadFileForm
from .models import Dataset, Sale


# --------------------------------------------------
# COMMON FILTER FUNCTION
# --------------------------------------------------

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


# --------------------------------------------------
# SALES DASHBOARD
# --------------------------------------------------

@login_required
def home(request):

    money = DecimalField(max_digits=14, decimal_places=2)

    revenue_sum = Sum(
        F('quantity') * F('unit_price'),
        output_field=money,
        default=0
    )

    profit_sum = Sum(
        F('quantity') * (F('unit_price') - F('cost')),
        output_field=money,
        default=0
    )

    filter_form = FilterForm(request.GET or None)

    sales = apply_filters(
        Sale.objects.filter(dataset__user=request.user, dataset__is_deleted=False),
        filter_form
    )

    # Summary cards
    totals = sales.aggregate(
        revenue=revenue_sum,
        profit=profit_sum,
        units=Sum('quantity', default=0),
    )

    orders = sales.values('order_id').distinct().count()

    totals['avg_order_value'] = (
        totals['revenue'] / orders if orders else 0
    )

    totals['profit_margin'] = (
        totals['profit'] / totals['revenue'] * 100
        if totals['revenue'] else 0
    )

    totals['avg_unit_revenue'] = (
        totals['revenue'] / totals['units']
        if totals['units'] else 0
    )

    # Revenue by region
    by_region = list(
        sales.values('region')
        .annotate(total=revenue_sum)
        .order_by('region')
    )

    totals['region_labels'] = [
        row['region'] for row in by_region
    ]

    totals['region_values'] = [
        float(row['total']) for row in by_region
    ]

    # Profit by region
    by_region_profit = list(
        sales.values('region')
        .annotate(total=profit_sum)
        .order_by('region')
    )

    totals['profit_region_values'] = [
        float(row['total']) for row in by_region_profit
    ]

    # Revenue by category
    by_category = list(
        sales.values('category')
        .annotate(total=revenue_sum)
        .order_by('category')
    )

    totals['category_labels'] = [
        row['category'] for row in by_category
    ]

    totals['category_values'] = [
        float(row['total']) for row in by_category
    ]

    # Profit by category
    by_category_profit = list(
        sales.values('category')
        .annotate(total=profit_sum)
        .order_by('category')
    )

    totals['profit_category_values'] = [
        float(row['total']) for row in by_category_profit
    ]

    # Product analysis
    by_product = sales.values('product').annotate(
        total=revenue_sum
    )

    totals['top_products'] = by_product.order_by('-total')[:10]

    totals['bottom_products'] = by_product.order_by('total')[:3]

    totals['units_by_product'] = (
        sales.values('product')
        .annotate(total=Sum('quantity'))
        .order_by('-total')
    )

    # Monthly revenue
    by_month = (
        sales.annotate(month=TruncMonth('order_date'))
        .values('month')
        .annotate(total=revenue_sum)
        .order_by('month')
    )

    months = list(by_month)

    totals['month_labels'] = [
        row['month'].strftime('%b %Y') for row in months
    ]

    totals['month_values'] = [
        float(row['total']) for row in months
    ]

    # Monthly profit
    by_month_profit = (
        sales.annotate(month=TruncMonth('order_date'))
        .values('month')
        .annotate(total=profit_sum)
        .order_by('month')
    )

    totals['month_profit_values'] = [
        float(row['total']) for row in by_month_profit
    ]

    # Best and worst months
    totals['best_month'] = max(
        months,
        key=lambda row: row['total'],
        default=None
    )

    totals['worst_month'] = min(
        months,
        key=lambda row: row['total'],
        default=None
    )

    # Month-over-month growth
    growth = None

    if len(months) > 1 and months[-2]['total']:
        growth = (
            (months[-1]['total'] - months[-2]['total'])
            / months[-2]['total']
        ) * 100

    totals['growth'] = growth

    # Key business insights
    insights = []

    if months and by_region:
        top_region = max(
            by_region,
            key=lambda row: row['total']
        )

        top_products = list(totals['top_products'])

        if top_products:
            top_product = top_products[0]

            insights.append(
                f"{top_region['region']} earns the most revenue."
            )

            insights.append(
                f"{top_product['product']} is the top product by revenue."
            )

    if growth is not None:
        direction = 'rose' if growth >= 0 else 'fell'

        insights.append(
            f"Revenue {direction} {abs(growth):.1f}% "
            f"from the previous month."
        )

    totals['insights'] = insights

    # Monthly sales target
    target = Decimal('500000')

    latest_revenue = (
        months[-1]['total'] if months else Decimal('0')
    )

    totals['target'] = target
    totals['latest_revenue'] = latest_revenue

    totals['latest_month'] = (
        months[-1]['month'] if months else None
    )

    totals['target_percent'] = round(
        float(latest_revenue / target * 100), 1
    )

    totals['target_bar'] = min(
        totals['target_percent'], 100
    )

    # Next-month revenue forecast
    month_totals = totals['month_values']
    count = len(month_totals)

    forecast = None

    if count >= 3:
        mean_x = (count - 1) / 2
        mean_y = sum(month_totals) / count

        top = sum(
            (i - mean_x) * (value - mean_y)
            for i, value in enumerate(month_totals)
        )

        bottom = sum(
            (i - mean_x) ** 2
            for i in range(count)
        )

        if bottom:
            forecast = max(
                mean_y + (top / bottom) * (count - mean_x),
                0
            )

    totals['forecast'] = forecast

    # Unusual sales detection
    rows = list(
        sales.values(
            'order_id',
            'order_date',
            'product',
            'quantity',
            'unit_price'
        )
    )

    amounts = [
        float(row['quantity'] * row['unit_price'])
        for row in rows
    ]

    anomalies = []

    if len(amounts) >= 5:
        mean = sum(amounts) / len(amounts)

        spread = (
            sum((amount - mean) ** 2 for amount in amounts)
            / len(amounts)
        ) ** 0.5

        for row, amount in zip(rows, amounts):

            if spread and abs(amount - mean) > 2 * spread:

                kind = (
                    'Unusually high'
                    if amount > mean
                    else 'Unusually low'
                )

                anomalies.append({
                    **row,
                    'amount': amount,
                    'type': kind
                })

    totals['anomalies'] = anomalies

    totals['filter_form'] = filter_form

    return render(
        request,
        'dashboard/home.html',
        totals
    )


# --------------------------------------------------
# CSV UPLOAD AND DATA QUALITY VALIDATION
# --------------------------------------------------

@login_required
def upload_file(request):

    form = UploadFileForm(
        request.POST or None,
        request.FILES or None
    )

    error = None

    columns = [
        'order_id',
        'order_date',
        'product',
        'category',
        'region',
        'quantity',
        'unit_price',
        'cost'
    ]

    if request.method == 'POST' and form.is_valid():

        file = form.cleaned_data['file']

        try:
            df = pd.read_csv(
                file,
                dtype={'order_id': str}
            )

            total_rows = len(df)

            missing_columns = [
                col for col in columns
                if col not in df.columns
            ]

            if missing_columns:
                raise ValueError(
                    'Required columns are missing: '
                    + ', '.join(missing_columns)
                )

            if total_rows == 0:
                raise ValueError('The CSV contains no records.')

            data = df[columns].copy()

            rejected = pd.Series(
                False,
                index=data.index
            )

            rejection_reasons = {}

            def record_rejection(mask, reason):

                eligible = (
                    mask.fillna(False) & ~rejected
                )

                count = int(eligible.sum())

                if count:
                    rejection_reasons[reason] = count
                    rejected.loc[eligible] = True

            # 1. Missing or blank values
            missing = data.apply(
                lambda col: (
                    col.isna()
                    | col.astype(str).str.strip().eq('')
                )
            ).any(axis=1)

            record_rejection(
                missing,
                'Missing required values'
            )

            # 2. Invalid dates
            parsed_dates = pd.to_datetime(
                data['order_date'],
                format='%Y-%m-%d',
                errors='coerce'
            )

            record_rejection(
                parsed_dates.isna(),
                'Invalid order dates'
            )

            # 3. Invalid numeric values
            numeric_columns = [
                'quantity',
                'unit_price',
                'cost'
            ]

            for column in numeric_columns:
                data[column] = pd.to_numeric(
                    data[column],
                    errors='coerce'
                )

            invalid_numbers = (
                data[numeric_columns].isna().any(axis=1)
            )

            record_rejection(
                invalid_numbers,
                'Invalid numeric values'
            )

            # 4. Invalid quantities
            record_rejection(
                data['quantity'] <= 0,
                'Quantity must be greater than zero'
            )

            # 5. Negative prices or costs
            record_rejection(
                (data['unit_price'] < 0)
                | (data['cost'] < 0),
                'Negative price or cost'
            )

            # 6. Duplicate records
            duplicates = data[columns].duplicated(
                keep='first'
            )

            record_rejection(
                duplicates,
                'Duplicate records'
            )

            # 7. Keep valid rows
            valid_data = data.loc[~rejected].copy()

            valid_data['order_date'] = (
                parsed_dates.loc[~rejected].dt.date
            )

            valid_data['quantity'] = (
                valid_data['quantity'].astype(int)
            )

            valid_data['unit_price'] = (
                valid_data['unit_price'].map(
                    lambda value: Decimal(str(value))
                )
            )

            valid_data['cost'] = (
                valid_data['cost'].map(
                    lambda value: Decimal(str(value))
                )
            )

            valid_rows = len(valid_data)
            rejected_rows = total_rows - valid_rows

            quality_report = {
                'total_rows': total_rows,
                'valid_rows': valid_rows,
                'rejected_rows': rejected_rows,
                'rejection_reasons': rejection_reasons
            }

        except (
            KeyError,
            ValueError,
            UnicodeDecodeError,
            pd.errors.ParserError,
            pd.errors.EmptyDataError
        ):
            error = (
                'Could not process this CSV. Check its format, '
                'required columns, and data values.'
            )

        else:

            # Save dataset and sales together
            with transaction.atomic():

                dataset = Dataset.objects.create(
                    user=request.user,
                    file_name=file.name,
                    total_rows=total_rows,
                    removed_rows=rejected_rows,
                    quality_report=quality_report
                )

                Sale.objects.bulk_create([
                    Sale(
                        dataset=dataset,
                        **row
                    )
                    for row in valid_data.to_dict('records')
                ])

            return redirect('history')

    return render(
        request,
        'dashboard/upload.html',
        {
            'form': form,
            'error': error
        }
    )


# --------------------------------------------------
# USER REGISTRATION
# --------------------------------------------------

def register(request):

    form = UserCreationForm(
        request.POST or None
    )

    if request.method == 'POST' and form.is_valid():

        user = form.save()

        login(request, user)

        return redirect('home')

    return render(
        request,
        'dashboard/register.html',
        {
            'form': form
        }
    )


# --------------------------------------------------
# EXCEL EXPORT
# --------------------------------------------------

@login_required
def export_excel(request):

    sales = Sale.objects.filter(
        dataset__user=request.user, dataset__is_deleted=False
    ).order_by('order_date')

    sales = apply_filters(
        sales,
        FilterForm(request.GET)
    )

    wb = Workbook()

    ws = wb.active
    ws.title = 'Sales'

    ws.append([
        'Order ID',
        'Date',
        'Product',
        'Category',
        'Region',
        'Quantity',
        'Unit Price',
        'Cost'
    ])

    for sale in sales:

        ws.append([
            sale.order_id,
            sale.order_date,
            sale.product,
            sale.category,
            sale.region,
            sale.quantity,
            sale.unit_price,
            sale.cost
        ])

    response = HttpResponse(
        content_type=(
            'application/vnd.openxmlformats-officedocument.'
            'spreadsheetml.sheet'
        )
    )

    response['Content-Disposition'] = (
        'attachment; filename="sales_report.xlsx"'
    )

    wb.save(response)

    return response


# --------------------------------------------------
# IMPORT HISTORY
# --------------------------------------------------

@login_required
def history(request):

    datasets = (
        Dataset.objects.filter(user=request.user, is_deleted=False)
        .annotate(rows=Count('sales'))
        .order_by('-uploaded_at')
    )

    return render(
        request,
        'dashboard/history.html',
        {
            'datasets': datasets
        }
    )


# --------------------------------------------------
# DELETE DATASET
# --------------------------------------------------

@login_required
@require_POST
def delete_dataset(request, dataset_id):

    dataset = get_object_or_404(
        Dataset,
        id=dataset_id,
        user=request.user
    )

    from django.utils import timezone

    dataset.is_deleted = True
    dataset.deleted_at = timezone.now()
    dataset.save(update_fields=['is_deleted', 'deleted_at'])

    return redirect('history')


# --------------------------------------------------
# ADVANCED REPORTS
# --------------------------------------------------


@login_required
def advanced_reports(request):

    money = DecimalField(max_digits=14, decimal_places=2)

    revenue_sum = Sum(
        F('quantity') * F('unit_price'),
        output_field=money,
        default=0
    )

    profit_sum = Sum(
        F('quantity') * (F('unit_price') - F('cost')),
        output_field=money,
        default=0
    )

    # Get only the logged-in user's datasets
    datasets = Dataset.objects.filter(
        user=request.user
    ).order_by('-uploaded_at')

    selected_ids = request.GET.getlist('datasets')

    if selected_ids:
        selected_datasets = datasets.filter(id__in=selected_ids)
    else:
        selected_datasets = datasets

    # Dataset comparison
    comparison = []

    for dataset in selected_datasets:

        dataset_sales = Sale.objects.filter(dataset=dataset)

        result = dataset_sales.aggregate(
            revenue=revenue_sum,
            profit=profit_sum,
            units=Sum('quantity', default=0),
            orders=Count('order_id', distinct=True)
        )

        comparison.append({
            'name': dataset.file_name,
            'uploaded_at': dataset.uploaded_at,
            'revenue': result['revenue'],
            'profit': result['profit'],
            'units': result['units'],
            'orders': result['orders']
        })

    # All sales belonging to the logged-in user
    all_sales = Sale.objects.filter(
        dataset__user=request.user, dataset__is_deleted=False
    )

    # Year-over-year comparison
    yearly_data = (
        all_sales
        .values('order_date__year')
        .annotate(
            revenue=revenue_sum,
            profit=profit_sum,
            units=Sum('quantity', default=0)
        )
        .order_by('order_date__year')
    )

    yearly_comparison = list(yearly_data)

    for index, row in enumerate(yearly_comparison):

        row['growth'] = None

        if index > 0:
            previous = yearly_comparison[index - 1]['revenue']

            if previous:
                row['growth'] = float(
                    (row['revenue'] - previous)
                    / previous * 100
                )

    # Quarter-over-quarter comparison
    quarterly_data = (
        all_sales
        .values(
            'order_date__year',
            'order_date__quarter'
        )
        .annotate(
            revenue=revenue_sum,
            profit=profit_sum,
            units=Sum('quantity', default=0)
        )
        .order_by(
            'order_date__year',
            'order_date__quarter'
        )
    )

    quarterly_comparison = list(quarterly_data)

    for index, row in enumerate(quarterly_comparison):

        row['growth'] = None

        if index > 0:
            previous = quarterly_comparison[index - 1]['revenue']

            if previous:
                row['growth'] = float(
                    (row['revenue'] - previous)
                    / previous * 100
                )

    # Monthly sales seasonality heatmap
    monthly_data = (
        all_sales
        .values(
            'order_date__year',
            'order_date__month'
        )
        .annotate(revenue=revenue_sum)
        .order_by(
            'order_date__year',
            'order_date__month'
        )
    )

    month_names = [
        'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
        'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'
    ]

    seasonality = {}

    for row in monthly_data:

        year = row['order_date__year']
        month = row['order_date__month']

        if year not in seasonality:
            seasonality[year] = [Decimal('0')] * 12

        seasonality[year][month - 1] = row['revenue']

    max_monthly_revenue = max(
        (
            revenue
            for revenues in seasonality.values()
            for revenue in revenues
        ),
        default=Decimal('0')
    )

    seasonality_heatmap = []

    for year, revenues in sorted(seasonality.items()):

        months = []

        for index, revenue in enumerate(revenues):

            level = 0

            if max_monthly_revenue > 0 and revenue > 0:
                level = min(
                    5,
                    int(
                        revenue / max_monthly_revenue * 5
                    )
                )

            months.append({
                'name': month_names[index],
                'revenue': revenue,
                'level': level
            })

        seasonality_heatmap.append({
            'year': year,
            'months': months
        })

    # Template context
    context = {
        'datasets': datasets,
        'selected_ids': [str(value) for value in selected_ids],
        'comparison': comparison,
        'yearly_comparison': yearly_comparison,
        'quarterly_comparison': quarterly_comparison,
        'seasonality_heatmap': seasonality_heatmap,
    }

    return render(
        request,
        'dashboard/reports.html',
        context
    )


def apply_dashboard_preset(sales, preset):
    from datetime import timedelta
    from django.utils import timezone

    today = timezone.localdate()

    if preset in ("7", "30", "90"):
        start_date = today - timedelta(days=int(preset) - 1)
        return sales.filter(order_date__date__gte=start_date, order_date__date__lte=today)

    if preset == "year":
        return sales.filter(
            order_date__year=today.year
        )

    return sales
