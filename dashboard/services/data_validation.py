import pandas as pd

REQUIRED_COLUMNS = [
    "order_id", "order_date", "product", "category",
    "region", "quantity", "unit_price", "cost"
]


def validate_sales_dataframe(dataframe):
    errors = []
    warnings = []

    missing = [
        column for column in REQUIRED_COLUMNS
        if column not in dataframe.columns
    ]

    if missing:
        errors.append("Missing columns: " + ", ".join(missing))
        return {"valid": False, "errors": errors, "warnings": warnings}

    if dataframe.empty:
        errors.append("The uploaded file contains no records.")

    if dataframe["order_id"].duplicated().any():
        warnings.append("Duplicate order IDs were found.")

    dates = pd.to_datetime(dataframe["order_date"], errors="coerce")
    if dates.isna().any():
        errors.append("Some order dates are invalid.")

    for column in ["quantity", "unit_price", "cost"]:
        values = pd.to_numeric(dataframe[column], errors="coerce")
        if values.isna().any():
            errors.append(f"{column} contains non-numeric values.")

    quantity = pd.to_numeric(dataframe["quantity"], errors="coerce")
    if (quantity <= 0).any():
        errors.append("Quantity must be greater than zero.")

    for column in ["unit_price", "cost"]:
        values = pd.to_numeric(dataframe[column], errors="coerce")
        if (values < 0).any():
            errors.append(f"{column} cannot contain negative values.")

    return {
        "valid": not errors,
        "errors": errors,
        "warnings": warnings,
        "total_rows": len(dataframe)
    }
