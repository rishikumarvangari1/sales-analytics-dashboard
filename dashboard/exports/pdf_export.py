from io import BytesIO
from django.http import HttpResponse
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


def export_sales_pdf(sales):
    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=25,
        leftMargin=25,
        topMargin=30,
        bottomMargin=30
    )

    styles = getSampleStyleSheet()
    elements = [
        Paragraph("Sales Analytics Report", styles["Title"]),
        Spacer(1, 15)
    ]

    data = [[
        "Order ID", "Date", "Product", "Category",
        "Region", "Qty", "Unit Price", "Cost", "Revenue", "Profit"
    ]]

    for sale in sales.iterator():
        revenue = sale.quantity * sale.unit_price
        profit = sale.quantity * (sale.unit_price - sale.cost)

        data.append([
            str(sale.order_id),
            str(sale.order_date),
            str(sale.product)[:25],
            str(sale.category)[:18],
            str(sale.region)[:18],
            str(sale.quantity),
            str(sale.unit_price),
            str(sale.cost),
            str(revenue),
            str(profit)
        ])

    if len(data) == 1:
        data.append(["No sales records"] + [""] * 9)

    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243b53")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white, colors.HexColor("#edf2f7")
        ])
    ]))

    elements.append(table)
    document.build(elements)

    response = HttpResponse(
        buffer.getvalue(),
        content_type="application/pdf"
    )
    response["Content-Disposition"] = 'attachment; filename="sales_report.pdf"'
    return response
