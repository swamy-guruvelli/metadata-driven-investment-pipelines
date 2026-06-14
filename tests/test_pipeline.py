from pathlib import Path

from metadata_pipeline.config import SourceConfig, load_config
from metadata_pipeline.engine import MemoryStore, extract


def test_config_only_provider_load_and_checkpoint() -> None:
    config = load_config(Path("config/providers/provider_a.yml"))
    records = extract(config)
    store = MemoryStore()

    first = store.apply(config, records)
    second = store.apply(config, [records[-1]])

    assert (first.loaded, first.rejected) == (2, 0)
    assert len(store.tables[config.name]) == 2
    assert second.checkpoint == "2026-01-02T10:00:00Z"


def test_full_refresh_and_quarantine() -> None:
    config = SourceConfig(
        name="accounts",
        format="json",
        location="unused.json",
        load_strategy="full",
        primary_key=["account_id"],
        mappings={"id": "account_id", "status": "status"},
        required=["account_id", "status"],
    )
    store = MemoryStore()
    store.apply(config, [{"id": "SYN-001", "status": "OPEN"}])
    result = store.apply(config, [{"id": "SYN-002", "status": ""}])

    assert result.rejected == 1
    assert store.tables["accounts"] == {}

