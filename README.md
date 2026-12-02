# Selects

[![CI](https://github.com/markzcheng/selects/actions/workflows/ci.yml/badge.svg)](https://github.com/markzcheng/selects/actions/workflows/ci.yml)

An async media-processing pipeline for short-form food videos. Drop in raw clips and get back transcripts, SRT captions, silence and scene-change detection, and (later) LLM-proposed selects as FCPXML for Final Cut Pro.

> **Status: work in progress.** Built step by step; this table is updated as each step lands.

## Why

Prepping a ~1 minute video for editing (transcribing, captioning, finding dead air, choosing the best moments) takes time before any creative work starts. Selects automates that prep. I use it on my own channel, so it has a real user and measurable results.

## Status

| Phase | What | State |
|---|---|---|
| 0 | Project setup, tooling, CI | done (CI green) |
| 1 | Pipeline core: audio, silence, scenes, transcript, SRT | in progress (probe, audio, proxy done) |
| 2 | Postgres job queue (`SKIP LOCKED`, leases, retries) | not started |
| 3 | API + object storage + CLI client | not started |
| 4 | FCPXML markers | not started |
| 5 | Deploy + docs (MVP) | not started |
| 6 | LLM-proposed selects | not started |
| 7 | Eval harness vs. my final edits | not started |
| 8 | Review UI | not started |

## Planned architecture

```mermaid
flowchart LR
    CLI[CLI on Mac<br/>makes 720p proxy] -->|presigned PUT| S3[(S3 / R2 storage)]
    CLI -->|POST /clips| API[FastAPI]
    API -->|insert clip + job| PG[(Postgres)]
    PG -->|SKIP LOCKED claim| W[Worker]
    W -->|download proxy| S3
    W --> P[ffmpeg → Whisper → silence + scenes → SRT / FCPXML]
    W -->|artifacts| S3
    CLI -->|poll job, download| API
```

## Design decisions

Every significant choice has a short write-up (context, options, tradeoffs) in [`docs/decisions.md`](docs/decisions.md). The roadmap is in [`docs/PLAN.md`](docs/PLAN.md).

## Development

Requires [uv](https://docs.astral.sh/uv/) and ffmpeg.

```bash
uv sync                          # install pinned dependencies
uv run pytest                    # tests
uv run ruff check . && uv run ruff format .
uv run pyright                   # type check
uv run pre-commit install        # enable local git hooks
```

Raw footage, proxies and transcripts are git-ignored and never committed; test media is generated synthetically.
