
import pandas as pd
import numpy as np


def clean_dataset(
    df: pd.DataFrame,
    missing_strategy: str = "median",
    remove_duplicates: bool = True,
    outlier_strategy: str = "none"
):

    cleaned_df = df.copy()

    original_rows = len(cleaned_df)

    # 1. Remove duplicate records
    duplicates_removed = 0

    if remove_duplicates:

        duplicates_removed = int(
            cleaned_df.duplicated().sum()
        )

        cleaned_df = cleaned_df.drop_duplicates()

    # 2. Handle missing values
    missing_before = int(
        cleaned_df.isnull().sum().sum()
    )

    numeric_columns = cleaned_df.select_dtypes(
        include=np.number
    ).columns

    categorical_columns = cleaned_df.select_dtypes(
        exclude=np.number
    ).columns

    if missing_strategy == "median":

        for column in numeric_columns:

            median_value = cleaned_df[column].median()

            if pd.notna(median_value):
                cleaned_df[column] = (
                    cleaned_df[column].fillna(median_value)
                )

    elif missing_strategy == "mean":

        for column in numeric_columns:

            mean_value = cleaned_df[column].mean()

            if pd.notna(mean_value):
                cleaned_df[column] = (
                    cleaned_df[column].fillna(mean_value)
                )

    elif missing_strategy == "mode":

        for column in cleaned_df.columns:

            modes = cleaned_df[column].mode(dropna=True)

            if not modes.empty:
                cleaned_df[column] = (
                    cleaned_df[column].fillna(modes.iloc[0])
                )

    elif missing_strategy == "drop":

        cleaned_df = cleaned_df.dropna()

    elif missing_strategy == "none":
        pass

    else:
        raise ValueError(
            "Invalid missing-value strategy."
        )

    missing_after = int(
        cleaned_df.isnull().sum().sum()
    )

    # 3. Handle numerical outliers
    outliers_handled = 0

    if outlier_strategy not in {"none", "cap", "drop"}:
        raise ValueError("Invalid outlier strategy.")

    if outlier_strategy != "none":

        for column in numeric_columns:

            series = cleaned_df[column].dropna()

            if len(series) < 4:
                continue

            q1 = series.quantile(0.25)
            q3 = series.quantile(0.75)

            iqr = q3 - q1

            lower = q1 - 1.5 * iqr
            upper = q3 + 1.5 * iqr

            outlier_mask = (
                (cleaned_df[column] < lower) |
                (cleaned_df[column] > upper)
            )

            outlier_count = int(outlier_mask.sum())

            if outlier_strategy == "cap":

                cleaned_df[column] = (
                    cleaned_df[column].clip(
                        lower=lower,
                        upper=upper
                    )
                )

                outliers_handled += outlier_count

            elif outlier_strategy == "drop":

                cleaned_df = cleaned_df.loc[
                    ~outlier_mask
                ]

                outliers_handled += outlier_count

    # 4. Generate cleaning summary
    summary = {
        "original_rows": original_rows,
        "cleaned_rows": len(cleaned_df),
        "duplicates_removed": duplicates_removed,
        "missing_values_before": missing_before,
        "missing_values_after": missing_after,
        "outliers_handled": outliers_handled,
        "rows_removed": original_rows - len(cleaned_df),
        "columns": len(cleaned_df.columns)
    }

    return cleaned_df, summary
