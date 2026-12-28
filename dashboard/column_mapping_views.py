import csv
import io

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.files.uploadedfile import SimpleUploadedFile
from django.shortcuts import render

from .views import upload_file

REQUIRED_FIELDS = [
    "order_id", "order_date", "product", "category",
    "region", "quantity", "unit_price", "cost"
]


@login_required
def csv_column_mapping(request):
    headers = []
    preview = []
    mapping = {}

    if request.method == "POST":
        uploaded = request.FILES.get("csv_file")

        if not uploaded:
            messages.error(request, "Choose a CSV file.")
        elif uploaded.size > 10 * 1024 * 1024:
            messages.error(request, "CSV file must be 10 MB or smaller.")
        elif not uploaded.name.lower().endswith(".csv"):
            messages.error(request, "Please upload a CSV file.")
        else:
            try:
                content = uploaded.read().decode("utf-8-sig")
                reader = csv.DictReader(io.StringIO(content))
                headers = reader.fieldnames or []
                rows = list(reader)
                preview = rows[:5]

                if not headers:
                    messages.error(request, "The CSV has no column headers.")
                elif len(headers) != len(set(headers)):
                    messages.error(request, "Duplicate CSV headers are not supported.")
                else:
                    mapping = {
                        field: request.POST.get(field, "")
                        for field in REQUIRED_FIELDS
                    }

                    if request.POST.get("mapping_only") != "1":
                        messages.info(
                            request,
                            "CSV preview loaded. Select a column for every required field."
                        )
                    elif not all(mapping.values()):
                        messages.error(request, "Map every required field.")
                    elif any(value not in headers for value in mapping.values()):
                        messages.error(request, "Select only columns present in the CSV.")
                    elif len(set(mapping.values())) != len(mapping):
                        messages.error(request, "Each required field must use a different CSV column.")
                    else:
                        output = io.StringIO()
                        writer = csv.writer(output)
                        writer.writerow(REQUIRED_FIELDS)
                        for row in rows:
                            writer.writerow([row[mapping[field]] for field in REQUIRED_FIELDS])

                        request.FILES["file"] = SimpleUploadedFile(
                            uploaded.name,
                            output.getvalue().encode("utf-8"),
                            content_type="text/csv",
                        )
                        return upload_file(request)

            except (UnicodeDecodeError, csv.Error):
                messages.error(
                    request,
                    "Unable to read this CSV file. Use a valid UTF-8 CSV."
                )

    return render(request, "dashboard/column_mapping.html", {
        "headers": headers,
        "preview": preview,
        "fields": REQUIRED_FIELDS,
        "mapping": mapping,
    })
