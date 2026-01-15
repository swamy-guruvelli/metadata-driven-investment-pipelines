CREATE TABLE IF NOT EXISTS pipeline_run (
    run_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_name text NOT NULL,
    load_strategy text NOT NULL,
    started_at timestamptz NOT NULL DEFAULT now(),
    completed_at timestamptz,
    received integer NOT NULL DEFAULT 0,
    loaded integer NOT NULL DEFAULT 0,
    rejected integer NOT NULL DEFAULT 0,
    checkpoint text,
    status text NOT NULL DEFAULT 'RUNNING'
);

CREATE TABLE IF NOT EXISTS quarantine_record (
    quarantine_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    run_id bigint NOT NULL REFERENCES pipeline_run(run_id),
    reason text NOT NULL,
    payload jsonb NOT NULL
);

CREATE TABLE IF NOT EXISTS ingested_record (
    record_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    run_id bigint NOT NULL REFERENCES pipeline_run(run_id),
    source_name text NOT NULL,
    payload jsonb NOT NULL
);
