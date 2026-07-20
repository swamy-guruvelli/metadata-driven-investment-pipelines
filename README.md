# Metadata-Driven Investment Data Pipelines

**Onboard a new data provider by writing a YAML file — no pipeline code required.**

A metadata contract defines format (CSV, JSON, XLSX), location (file, HTTP),
field mapping, required columns, and load strategy. The engine reads the contract,
extracts the data, applies the mapping, and routes valid records to PostgreSQL while
quarantining anything that fails required-field checks.

```mermaid
flowchart LR
    A[YAML contract] --> B[Pydantic validation]
    C[HTTP / CSV / JSON / XLSX / drop] --> D[Generic extractor]
    B --> D
    D --> E[Mapping + required-field checks]
    E --> F[(PostgreSQL)]
    E --> G[Quarantine]
    F --> H[dbt health models]
```

## Quick start

```bash
uv sync
uv run metadata-pipeline validate config/providers/provider_a.yml
uv run metadata-pipeline run config/providers/provider_a.yml
uv run pytest
```

Add `--persist` after `docker compose up` to write into PostgreSQL.

```
source=provider_a_transactions received=2 loaded=2 rejected=0
checkpoint=2026-01-02T10:00:00Z
```

`config/providers/provider_b.yml` demonstrates a second provider added with zero code
changes — just a contract review.

## Load strategies

| Strategy | Behaviour |
|----------|-----------|
| `full` | Replaces the target table on each run |
| `incremental` | Upserts on declared keys, advances a watermark |
| `snapshot` | Appends every observation for point-in-time replay |

Invalid records are quarantined with both the original payload and the rejection reason.

## Data policy

Committed fixtures use `SYN-` IDs. Public adapters can target FCA, BoE, or
Companies House data, but raw downloads and personal fields are never committed.
