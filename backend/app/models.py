from datetime import datetime

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON
from app.database import Base


class Dataset(Base):
    __tablename__ = "datasets"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(20))
    file_size_bytes = Column(Integer)
    row_count = Column(Integer)
    column_count = Column(Integer)
    profile = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)


class CleanedDataset(Base):
    __tablename__ = "cleaned_datasets"

    id = Column(Integer, primary_key=True, index=True)
    dataset_id = Column(
        Integer,
        ForeignKey("datasets.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    file_path = Column(String(500), nullable=False)
    cleaning_options = Column(JSON, nullable=False)
    cleaning_summary = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)