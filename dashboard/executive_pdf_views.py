from decimal import Decimal
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.utils import timezone
from django.db.models import Sum, F, ExpressionWrapper, DecimalField
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet

from .models import Sale


@login_required
def executive_pdf_report(request):
    sales = Sale.objects.filter(
        dataset__user=request.user,
        dataset__is_deleted=False
    )

    revenue_expression = ExpressionWrapper(
        F("quantity") * F("unit_price"),
        output_field=DecimalField(max_digits=20, decimal_places=2)
    )
    cost_expression = ExpressionWrapper(
        F("quantity") * F("cost"),
        output_field=DecimalField(max_digits=20, decimal_places=2)
    )

    totals = sales.aggregate(
        revenue=Sum(revenue_expression),
        cost=Sum(cost_expression),
        quantity=Sum("quantity"),
    )

    revenue = totals["revenue"] or Decimal("0")
    cost = totals["cost"] or Decimal("0")
    profit = revenue - cost

    products = (
        sales.values("product")
        .annotate(revenue=Sum(revenue_expression))
        .order_by("-revenue")[:10]
    )

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="sales_executive_report.pdf"'

    document = SimpleDocTemplate(response, pagesize=A4)
    styles = getSampleStyleSheet()
    content = [
        Paragraph("Sales Analytics - Executive Report", styles["Title"]),
        Spacer(1, 12),
        Paragraph(
            "Generated: " + timezone.localtime().strftime("%d %b %Y, %H:%M"),
            styles["Normal"]
        ),
        Spacer(1, 18),
    ]

    summary = [
        ["Metric", "Value"],
        ["Total Revenue", f"{revenue:.2f}"],
        ["Total Cost", f"{cost:.2f}"],
        ["Total Profit", f"{profit:.2f}"],
        ["Total Quantity Sold", str(totals["quantity"] or 0)],
        ["Transactions", str(sales.count())],
        ["Unique Products", str(sales.values("product").distinct().count())],
    ]

    table = Table(summary, colWidths=[230, 220])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#23456b")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))
    content.extend([table, Spacer(1, 20)])

    content.append(Paragraph("Top 10 Products by Revenue", styles["Heading2"]))

    product_data = [["Product", "Revenue"]]
    for item in products:
        product_data.append([item["product"], f'{item["revenue"]:.2f}'])

    product_table = Table(product_data, colWidths=[280, 170])
    product_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#23456b")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 7),
    ]))
    content.append(product_table)

    document.build(content)
    return response
