from pathlib import Path
from typing import Literal

from pydantic import BaseModel

FILE = Path("index/models.json")
Model = Literal["haiku", "sonnet", "opus"]  # nothing else is accepted


class Models(BaseModel):
    answer: Model = "sonnet"
    graph: Model = "sonnet"
    judge: Model = "sonnet"
    rewrite: Model = "haiku"


def load_models():
    return Models.model_validate_json(FILE.read_text()) if FILE.exists() else Models()


def save_models(models):
    FILE.write_text(models.model_dump_json(indent=2))