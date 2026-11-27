
from pathlib import Path

import pandas as pd

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Dataset, CleanedDataset
from app.schemas import CleaningRequest, RegressionRequest

from app.services.cleaning import clean_dataset

from app.services.statistics import (
    descriptive_statistics,
    correlation_analysis,
    group_comparison,
    independent_t_test,
    linear_regression
)

from uuid import uuid4


router = APIRouter(
    prefix="/analytics",
    tags=["Research Analytics"]
)


def load_dataset(dataset_id: int, db: Session):

    dataset = (
        db.query(Dataset)
        .filter(Dataset.id == dataset_id)
        .first()
    )

    if dataset is None:
        raise HTTPException(
            status_code=404,
            detail="Dataset not found."
        )

    file_path = Path(dataset.file_path)

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Dataset file not found on storage."
        )

    try:

        if dataset.file_type == ".csv":
            df = pd.read_csv(file_path)

        elif dataset.file_type == ".xlsx":
            df = pd.read_excel(file_path, engine="openpyxl")

        else:
            raise HTTPException(
                status_code=400,
                detail="Unsupported dataset format."
            )

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Could not load dataset: {str(error)}"
        )

    return dataset, df


# --------------------------------------------------
# CLEANING
# --------------------------------------------------

@router.post("/{dataset_id}/clean")
def clean_uploaded_dataset(
    dataset_id: int,
    request: CleaningRequest,
    db: Session = Depends(get_db)
):

    dataset, df = load_dataset(dataset_id, db)

    try:

        cleaned_df, summary = clean_dataset(
            df,
            missing_strategy=request.missing_strategy,
            remove_duplicates=request.remove_duplicates,
            outlier_strategy=request.outlier_strategy
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    stored_filename = f"cleaned_{uuid4().hex}.csv"

    output_path = (
        Path(dataset.file_path).parent / stored_filename
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    cleaned_df.to_csv(
        output_path,
        index=False
    )

    options = request.model_dump()

    try:

        cleaned_record = CleanedDataset(
            dataset_id=dataset_id,
            file_path=str(output_path),
            cleaning_options=options,
            cleaning_summary=summary
        )

        db.add(cleaned_record)
        db.commit()
        db.refresh(cleaned_record)

    except Exception:

        db.rollback()
        output_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail="Failed to save cleaned dataset."
        )

    return {
        "message": "Dataset cleaned successfully",
        "cleaned_dataset_id": cleaned_record.id,
        "original_dataset_id": dataset_id,
        "cleaning_options": options,
        "summary": summary
    }


# --------------------------------------------------
# DESCRIPTIVE STATISTICS
# --------------------------------------------------

@router.get("/{dataset_id}/descriptive")
def get_descriptive_statistics(
    dataset_id: int,
    db: Session = Depends(get_db)
):

    _, df = load_dataset(dataset_id, db)

    try:

        results = descriptive_statistics(df)

        return {
            "dataset_id": dataset_id,
            "statistics": results
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# --------------------------------------------------
# CORRELATION
# --------------------------------------------------

@router.get("/{dataset_id}/correlation")
def get_correlation(
    dataset_id: int,
    method: str = "pearson",
    db: Session = Depends(get_db)
):

    _, df = load_dataset(dataset_id, db)

    try:

        results = correlation_analysis(
            df,
            method
        )

        return {
            "dataset_id": dataset_id,
            **results
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# --------------------------------------------------
# GROUP COMPARISON
# --------------------------------------------------

@router.get("/{dataset_id}/group-comparison")
def get_group_comparison(
    dataset_id: int,
    group_column: str,
    value_column: str,
    db: Session = Depends(get_db)
):

    _, df = load_dataset(dataset_id, db)

    try:

        results = group_comparison(
            df,
            group_column,
            value_column
        )

        return {
            "dataset_id": dataset_id,
            **results
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# --------------------------------------------------
# HYPOTHESIS TESTING
# --------------------------------------------------

@router.get("/{dataset_id}/t-test")
def run_t_test(
    dataset_id: int,
    group_column: str,
    value_column: str,
    group_a: str,
    group_b: str,
    db: Session = Depends(get_db)
):

    _, df = load_dataset(dataset_id, db)

    try:

        results = independent_t_test(
            df,
            group_column,
            value_column,
            group_a,
            group_b
        )

        return {
            "dataset_id": dataset_id,
            **results
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# --------------------------------------------------
# LINEAR REGRESSION
# --------------------------------------------------

@router.post("/{dataset_id}/regression")
def run_regression(
    dataset_id: int,
    request: RegressionRequest,
    db: Session = Depends(get_db)
):

    _, df = load_dataset(dataset_id, db)

    try:

        results = linear_regression(
            df,
            request.target,
            request.predictors
        )

        return {
            "dataset_id": dataset_id,
            **results
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
