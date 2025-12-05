from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field, model_validator


class SourceConfig(BaseModel):
    name: str
    format: Literal["csv", "json", "xlsx"]
    location: str
    load_strategy: Literal["full", "incremental", "snapshot"]
    primary_key: list[str] = Field(min_length=1)
    watermark_field: str | None = None
    mappings: dict[str, str]
    required: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def incremental_requires_watermark(self) -> SourceConfig:
        if self.load_strategy == "incremental" and not self.watermark_field:
            raise ValueError("incremental sources require watermark_field")
        return self


def load_config(path: Path) -> SourceConfig:
    return SourceConfig.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
