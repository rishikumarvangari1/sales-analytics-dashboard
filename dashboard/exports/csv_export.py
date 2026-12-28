import csv
from django.http import HttpResponse


def export_sales_csv(sales):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="sales_report.csv"'

    writer = csv.writer(response)
    writer.writerow([
        "Order ID", "Order Date", "Product", "Category",
        "Region", "Quantity", "Unit Price", "Cost",
        "Revenue", "Profit"
    ])

    for sale in sales.iterator():
        revenue = sale.quantity * sale.unit_price
        profit = sale.quantity * (sale.unit_price - sale.cost)

        writer.writerow([
            sale.order_id, sale.order_date, sale.product,
            sale.category, sale.region, sale.quantity,
            sale.unit_price, sale.cost, revenue, profit
        ])

    return response
