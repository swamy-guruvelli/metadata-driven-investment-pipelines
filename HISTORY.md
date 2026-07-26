# Implementation history

> This is a reconstructed implementation narrative written after the MVP was
> assembled. It documents the order of ideas and technical decisions; it is not
> a record of Git commit dates or evidence that work occurred on specific dates.

## 1. Metadata contract

The initial design moved format, location, mappings, keys, required fields, load
strategy, and watermark rules into validated YAML configuration.

## 2. Generic ingestion

Reusable CSV, JSON, XLSX, file, and HTTP extraction paths were added. One
normalisation function applies mappings and quarantines records missing required
canonical fields.

## 3. Load semantics

The reference store demonstrates full replacement, incremental upsert, and
snapshot retention. PostgreSQL tables record runs, checkpoints, payloads, and
quarantine details.

## 4. Portfolio evidence

Two fictional provider configurations demonstrate that a second provider can be
introduced without provider-specific pipeline code. Tests cover checkpoints,
configuration-only onboarding, refresh behaviour, and quarantine handling.

