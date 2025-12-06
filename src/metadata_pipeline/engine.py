from __future__ import annotations

import csv
import json
from dataclasses import dataclass, field
from io import BytesIO, StringIO
from pathlib import Path
from typing import Any

import httpx
from openpyxl import load_workbook

from .config import SourceConfig


@dataclass
class RunResult:
    source: str
    received: int
    loaded: int
    rejected: int
    checkpoint: str | None
    quarantine: list[dict[str, Any]] = field(default_factory=list)


class MemoryStore:
    """Reference sink proving load semantics without infrastructure."""

    def __init__(self) -> None:
        self.tables: dict[str, dict[tuple[object, ...], dict[str, Any]]] = {}
        self.snapshots: dict[str, list[dict[str, Any]]] = {}
        self.checkpoints: dict[str, str] = {}
        self.runs: list[RunResult] = []

    def apply(self, config: SourceConfig, records: list[dict[str, Any]]) -> RunResult:
        mapped, rejected = normalise(config, records)
        table = self.tables.setdefault(config.name, {})
        if config.load_strategy == "full":
            table.clear()
        for record in mapped:
            key = tuple(record[field] for field in config.primary_key)
            table[key] = record
        if config.load_strategy == "snapshot":
            self.snapshots.setdefault(config.name, []).extend(mapped)
        checkpoint = None
        if config.watermark_field and mapped:
            checkpoint = str(max(record[config.watermark_field] for record in mapped))
            self.checkpoints[config.name] = checkpoint
        result = RunResult(
            source=config.name,
            received=len(records),
            loaded=len(mapped),
            rejected=len(rejected),
            checkpoint=checkpoint,
            quarantine=rejected,
        )
        self.runs.append(result)
        return result


def extract(config: SourceConfig) -> list[dict[str, Any]]:
    content = _read(config.location)
    if config.format == "csv":
        return list(csv.DictReader(StringIO(content.decode("utf-8-sig"))))
    if config.format == "json":
        decoded = json.loads(content)
        return decoded if isinstance(decoded, list) else decoded["items"]
    workbook = load_workbook(BytesIO(content), read_only=True, data_only=True)
    rows = workbook.active.iter_rows(values_only=True)
    headers = [str(value) for value in next(rows)]
    return [dict(zip(headers, row, strict=True)) for row in rows]


def normalise(
    config: SourceConfig,
    records: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    accepted: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    for record in records:
        mapped = {
            target: record[source]
            for source, target in config.mappings.items()
            if source in record
        }
        missing = [field for field in config.required if mapped.get(field) in (None, "")]
        if missing:
            rejected.append({"record": record, "reason": f"missing required: {', '.join(missing)}"})
        else:
            accepted.append(mapped)
    return accepted, rejected


def _read(location: str) -> bytes:
    if location.startswith(("https://", "http://")):
        response = httpx.get(location, timeout=30, follow_redirects=True)
        response.raise_for_status()
        return response.content
    return Path(location).read_bytes()

