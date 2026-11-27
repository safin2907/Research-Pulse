
from pydantic import BaseModel, Field
from typing import Literal


class CleaningRequest(BaseModel):

    missing_strategy: Literal[
        "median",
        "mean",
        "mode",
        "drop",
        "none"
    ] = "median"

    remove_duplicates: bool = True

    outlier_strategy: Literal[
        "none",
        "cap",
        "drop"
    ] = "none"


class RegressionRequest(BaseModel):

    target: str

    predictors: list[str] = Field(min_length=1)
