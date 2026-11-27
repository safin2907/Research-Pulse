
import os
from pathlib import Path
from uuid import uuid4

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Dataset

from app.services.ingestion import (
    validate_file,
    read_dataset
)

from app.services.profiling import profile_dataset


router = APIRouter(
    prefix="/datasets",
    tags=["Datasets"]
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def get_upload_directory():

    upload_dir = Path(
        os.getenv("UPLOAD_DIR", "data/uploads")
    )

    if not upload_dir.is_absolute():
        upload_dir = PROJECT_ROOT / upload_dir

    upload_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    return upload_dir


@router.post("/upload")
async def upload_dataset(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required."
        )

    max_size_mb = int(
        os.getenv("MAX_UPLOAD_SIZE_MB", "25")
    )

    max_size_bytes = max_size_mb * 1024 * 1024

    file_content = await file.read(max_size_bytes + 1)

    if len(file_content) > max_size_bytes:

        raise HTTPException(
            status_code=413,
            detail=f"File exceeds {max_size_mb} MB limit."
        )

    try:

        extension = validate_file(
            file.filename,
            file_content
        )

        df = read_dataset(
            file_content,
            extension
        )

        profile = profile_dataset(df)

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    # Generate a unique server-side filename
    stored_filename = f"{uuid4().hex}{extension}"

    upload_dir = get_upload_directory()

    file_path = upload_dir / stored_filename

    # Save the original uploaded file
    file_path.write_bytes(file_content)

    try:

        dataset = Dataset(
            filename=stored_filename,
            original_filename=Path(file.filename).name,
            file_path=str(file_path),
            file_type=extension,
            file_size_bytes=len(file_content),
            row_count=len(df),
            column_count=len(df.columns),
            profile=profile
        )

        db.add(dataset)

        db.commit()

        db.refresh(dataset)

    except Exception:

        db.rollback()

        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail="Failed to save dataset metadata."
        )

    return {
        "message": "Dataset uploaded successfully",
        "dataset_id": dataset.id,
        "filename": dataset.original_filename,
        "stored_filename": dataset.filename,
        "rows": dataset.row_count,
        "columns": dataset.column_count,
        "file_size_bytes": dataset.file_size_bytes,
        "profile": profile
    }


@router.get("/")
def get_datasets(
    db: Session = Depends(get_db)
):

    datasets = (
        db.query(Dataset)
        .order_by(Dataset.created_at.desc())
        .all()
    )

    return [
        {
            "id": dataset.id,
            "filename": dataset.original_filename,
            "file_type": dataset.file_type,
            "rows": dataset.row_count,
            "columns": dataset.column_count,
            "created_at": dataset.created_at
        }
        for dataset in datasets
    ]


@router.get("/{dataset_id}")
def get_dataset(
    dataset_id: int,
    db: Session = Depends(get_db)
):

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

    return {
        "id": dataset.id,
        "filename": dataset.original_filename,
        "file_type": dataset.file_type,
        "rows": dataset.row_count,
        "columns": dataset.column_count,
        "file_size_bytes": dataset.file_size_bytes,
        "created_at": dataset.created_at,
        "profile": dataset.profile
    }
