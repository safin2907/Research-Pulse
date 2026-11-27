
from pathlib import Path
from io import BytesIO

import pandas as pd


ALLOWED_EXTENSIONS = {".csv", ".xlsx"}


def validate_file(filename: str, file_content: bytes):

    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError(
            "Only CSV and XLSX files are supported."
        )

    if not file_content:
        raise ValueError("The uploaded file is empty.")

    return extension


def read_dataset(file_content: bytes, extension: str):

    file_buffer = BytesIO(file_content)

    try:

        if extension == ".csv":

            df = pd.read_csv(file_buffer)

        elif extension == ".xlsx":

            df = pd.read_excel(
                file_buffer,
                engine="openpyxl"
            )

        else:
            raise ValueError("Unsupported file format.")

    except Exception as error:

        raise ValueError(
            f"Could not read dataset: {str(error)}"
        )

    if df.empty:
        raise ValueError(
            "The uploaded dataset contains no records."
        )

    # Clean column names
    df.columns = [
        str(column).strip()
        for column in df.columns
    ]

    # Check for empty column names
    if any(not column for column in df.columns):
        raise ValueError(
            "Dataset contains empty column names."
        )

    # Check for duplicate column names
    if df.columns.duplicated().any():
        raise ValueError(
            "Dataset contains duplicate column names."
        )

    return df
