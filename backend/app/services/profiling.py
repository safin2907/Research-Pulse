
import pandas as pd
import numpy as np


def profile_dataset(df: pd.DataFrame) -> dict:

    total_rows = len(df)
    total_columns = len(df.columns)

    # Overall missing-value analysis
    total_missing = int(df.isnull().sum().sum())

    total_cells = total_rows * total_columns

    missing_percentage = (
        round((total_missing / total_cells) * 100, 2)
        if total_cells > 0 else 0
    )

    # Duplicate analysis
    duplicate_rows = int(df.duplicated().sum())

    column_profiles = []

    for column in df.columns:

        series = df[column]

        missing_count = int(series.isnull().sum())

        missing_percent = (
            round((missing_count / total_rows) * 100, 2)
            if total_rows > 0 else 0
        )

        unique_count = int(series.nunique())

        column_profile = {
            "column_name": str(column),
            "data_type": str(series.dtype),
            "missing_values": missing_count,
            "missing_percentage": missing_percent,
            "unique_values": unique_count,
            "is_constant": unique_count <= 1,
        }

        # Numerical column analysis
        if pd.api.types.is_numeric_dtype(series):

            column_profile["statistics"] = {
                "mean": _safe_number(series.mean()),
                "median": _safe_number(series.median()),
                "std": _safe_number(series.std()),
                "min": _safe_number(series.min()),
                "max": _safe_number(series.max()),
            }

            # IQR outlier detection
            clean_series = series.dropna()

            if len(clean_series) > 0:

                q1 = clean_series.quantile(0.25)
                q3 = clean_series.quantile(0.75)

                iqr = q3 - q1

                lower_bound = q1 - 1.5 * iqr
                upper_bound = q3 + 1.5 * iqr

                outliers = (
                    (clean_series < lower_bound) |
                    (clean_series > upper_bound)
                )

                column_profile["outliers"] = int(
                    outliers.sum()
                )

            else:
                column_profile["outliers"] = 0

        column_profiles.append(column_profile)

    return {
        "overview": {
            "total_rows": total_rows,
            "total_columns": total_columns,
            "total_missing_values": total_missing,
            "missing_percentage": missing_percentage,
            "duplicate_rows": duplicate_rows,
        },
        "columns": column_profiles,
    }


def _safe_number(value):

    if pd.isna(value):
        return None

    return float(value)
