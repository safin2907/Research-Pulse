
import numpy as np
import pandas as pd

from scipy import stats
import statsmodels.api as sm


def descriptive_statistics(df: pd.DataFrame):

    numerical_df = df.select_dtypes(
        include=np.number
    )

    if numerical_df.empty:
        raise ValueError(
            "No numerical columns available for analysis."
        )

    results = {}

    for column in numerical_df.columns:

        series = numerical_df[column].dropna()

        if series.empty:
            continue

        results[column] = {
            "count": int(series.count()),
            "mean": float(series.mean()),
            "median": float(series.median()),
            "std": _safe_float(series.std()),
            "variance": _safe_float(series.var()),
            "min": float(series.min()),
            "max": float(series.max()),
            "q1": float(series.quantile(0.25)),
            "q3": float(series.quantile(0.75)),
            "skewness": _safe_float(series.skew()),
            "kurtosis": _safe_float(series.kurtosis())
        }

    return results


def _safe_float(value):

    if pd.isna(value) or not np.isfinite(value):
        return None

    return float(value)


# correlation analysis


def correlation_analysis(
    df: pd.DataFrame,
    method: str = "pearson"
):

    if method not in {"pearson", "spearman", "kendall"}:
        raise ValueError("Unsupported correlation method.")

    numerical_df = df.select_dtypes(
        include=np.number
    )

    if numerical_df.shape[1] < 2:
        raise ValueError(
            "At least two numerical columns are required."
        )

    correlation = numerical_df.corr(
        method=method
    )

    return {
        "method": method,
        "correlation_matrix": correlation.to_dict()
    }


# hypothesis testing


def independent_t_test(
    df: pd.DataFrame,
    group_column: str,
    value_column: str,
    group_a: str,
    group_b: str
):

    if group_column not in df.columns:
        raise ValueError("Group column not found.")

    if value_column not in df.columns:
        raise ValueError("Value column not found.")

    if not pd.api.types.is_numeric_dtype(df[value_column]):
        raise ValueError("Value column must be numerical.")

    group_1 = df.loc[
        df[group_column].astype(str) == group_a,
        value_column
    ].dropna()

    group_2 = df.loc[
        df[group_column].astype(str) == group_b,
        value_column
    ].dropna()

    if len(group_1) < 2 or len(group_2) < 2:
        raise ValueError(
            "Each group needs at least two valid observations."
        )

    # Welch's independent samples t-test
    test_result = stats.ttest_ind(
        group_1,
        group_2,
        equal_var=False
    )

    mean_difference = float(
        group_1.mean() - group_2.mean()
    )

    variance_1 = group_1.var(ddof=1)
    variance_2 = group_2.var(ddof=1)

    n1 = len(group_1)
    n2 = len(group_2)

    standard_error = np.sqrt(
        variance_1 / n1 + variance_2 / n2
    )

    df_welch = (
        (variance_1 / n1 + variance_2 / n2) ** 2
        /
        (
            (variance_1 / n1) ** 2 / (n1 - 1)
            +
            (variance_2 / n2) ** 2 / (n2 - 1)
        )
    )

    critical_value = stats.t.ppf(
        0.975,
        df_welch
    )

    margin = critical_value * standard_error

    ci_lower = mean_difference - margin
    ci_upper = mean_difference + margin

    p_value = float(test_result.pvalue)

    return {
        "test": "Welch's independent samples t-test",
        "group_a": group_a,
        "group_b": group_b,
        "sample_size_a": n1,
        "sample_size_b": n2,
        "mean_a": float(group_1.mean()),
        "mean_b": float(group_2.mean()),
        "mean_difference": mean_difference,
        "t_statistic": float(test_result.statistic),
        "degrees_of_freedom": float(df_welch),
        "p_value": p_value,
        "confidence_interval_95": {
            "lower": float(ci_lower),
            "upper": float(ci_upper)
        },
        "significant_at_0_05": p_value < 0.05,
        "interpretation": (
            "Statistically significant difference detected."
            if p_value < 0.05
            else "No statistically significant difference detected."
        )
    }


# linear regression analysis


def linear_regression(
    df: pd.DataFrame,
    target: str,
    predictors: list[str]
):

    required_columns = [target] + predictors

    if len(set(required_columns)) != len(required_columns):
        raise ValueError(
            "Target and predictor columns must be different."
        )

    for column in required_columns:

        if column not in df.columns:
            raise ValueError(
                f"Column not found: {column}"
            )

        if not pd.api.types.is_numeric_dtype(df[column]):
            raise ValueError(
                f"Column must be numerical: {column}"
            )

    data = df[required_columns].copy()

    data = data.replace(
        [np.inf, -np.inf],
        np.nan
    ).dropna()

    if len(data) <= len(predictors) + 1:
        raise ValueError(
            "Insufficient observations for regression."
        )

    X = data[predictors]
    y = data[target]

    X = sm.add_constant(X)

    model = sm.OLS(y, X).fit()

    confidence_intervals = model.conf_int()

    coefficients = {}

    for column in model.params.index:

        coefficients[column] = {
            "coefficient": float(model.params[column]),
            "p_value": float(model.pvalues[column]),
            "confidence_interval_95": {
                "lower": float(confidence_intervals.loc[column, 0]),
                "upper": float(confidence_intervals.loc[column, 1])
            }
        }

    return {
        "model": "Ordinary Least Squares",
        "dependent_variable": target,
        "independent_variables": predictors,
        "observations": int(model.nobs),
        "r_squared": float(model.rsquared),
        "adjusted_r_squared": float(model.rsquared_adj),
        "f_statistic": _safe_float(model.fvalue),
        "model_p_value": _safe_float(model.f_pvalue),
        "coefficients": coefficients
    }

