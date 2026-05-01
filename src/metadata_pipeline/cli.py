import json
from pathlib import Path

import typer

from .config import load_config
from .engine import MemoryStore, extract
from .repository import persist_run

app = typer.Typer(no_args_is_help=True)


@app.command()
def run(
    config_path: Path,
    persist: bool = typer.Option(False, help="Persist the run to Docker PostgreSQL."),
) -> None:
    config = load_config(config_path)
    records = extract(config)
    result = MemoryStore().apply(config, records)
    if persist:
        run_id = persist_run(config, records, result)
        typer.echo(f"postgres_run_id={run_id}")
    typer.echo(json.dumps(result.__dict__, default=str, indent=2))


@app.command()
def validate(config_path: Path) -> None:
    config = load_config(config_path)
    typer.echo(f"valid source={config.name} strategy={config.load_strategy}")


if __name__ == "__main__":
    app()
