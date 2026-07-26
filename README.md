# Metadata-Driven Investment Data Pipelines

Personal data engineering project showing how a new fictional investment feed can be
onboarded through reviewed metadata instead of a separate pipeline codebase.

See [HISTORY.md](HISTORY.md) for the reconstructed implementation narrative.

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

## Quickstart

```bash
uv sync
uv run metadata-pipeline validate config/providers/provider_a.yml
uv run metadata-pipeline run config/providers/provider_a.yml
uv run pytest
cp .env.example .env
```

`provider_b.yml` demonstrates configuration-only onboarding. Supply its fictional JSON
drop under `data/incoming/` before running it.
After `docker compose up`, add `--persist` to record source payloads, run metrics, and
quarantine details in PostgreSQL.

```text
source=provider_a_transactions received=2 loaded=2 rejected=0
checkpoint=2026-01-02T10:00:00Z
```

## Load semantics

- `full` replaces the target table.
- `incremental` upserts by declared keys and advances a watermark.
- `snapshot` retains observations for point-in-time comparison.
- Invalid required fields are quarantined with a reason and original payload.

## Privacy and source policy

Committed examples use only `SYN-` identifiers. Production-shaped public source
configurations can target FCA numerical datasets, Bank of England statistics, or
Companies House bulk products, but raw downloads and unused personal/address fields must
not be committed.
