from __future__ import annotations

import json
import os
from typing import Any

import psycopg

from .config import SourceConfig
from .engine import RunResult


def persist_run(
    config: SourceConfig,
    records: list[dict[str, Any]],
    result: RunResult,
) -> int:
    database_url = os.environ["DATABASE_URL"]
    with psycopg.connect(database_url) as connection, connection.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO pipeline_run (
                source_name, load_strategy, completed_at, received, loaded,
                rejected, checkpoint, status
            ) VALUES (%s, %s, now(), %s, %s, %s, %s, 'SUCCEEDED')
            RETURNING run_id
            """,
            (
                config.name,
                config.load_strategy,
                result.received,
                result.loaded,
                result.rejected,
                result.checkpoint,
            ),
        )
        run_id = cursor.fetchone()[0]
        cursor.executemany(
            "INSERT INTO ingested_record (run_id, source_name, payload) VALUES (%s, %s, %s)",
            [(run_id, config.name, json.dumps(record)) for record in records],
        )
        cursor.executemany(
            "INSERT INTO quarantine_record (run_id, reason, payload) VALUES (%s, %s, %s)",
            [
                (run_id, item["reason"], json.dumps(item["record"]))
                for item in result.quarantine
            ],
        )
    return int(run_id)
