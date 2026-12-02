# Selects

Async media pipeline for Mark's ~1 min food videos. It takes raw clips and produces a transcript, SRT captions, silence and scene detection, and (later) LLM-chosen selects, all as FCPXML for Final Cut Pro.
Two goals: real time savings, and a **portfolio-quality repo for a resume**.

## Where things are
- `docs/PLAN.md`: phases and checkboxes. **The first unchecked box is the current step.**
- `docs/decisions.md`: ADRs. Add one for every significant design choice.
- `docs/brief.md`: the original brief (history only; don't edit).

## Stack (see ADRs)
Python 3.12, uv, FastAPI, Pydantic v2, SQLAlchemy 2 + Alembic, Postgres (a hand-written SKIP LOCKED queue), S3 storage (MinIO in dev, R2 in prod), faster-whisper, ffmpeg, PySceneDetect, Typer CLI. Dev: OrbStack runs only Postgres and MinIO; the API and worker run natively.

## Commands
- `uv run pytest` · `uv run ruff check . && uv run ruff format .` · `uv run pyright`
- `docker compose up -d` (Postgres + MinIO) · `uv run alembic upgrade head`

## Conventions
- `src/selects/pipeline/` = pure functions with no database or storage I/O. Database, storage and the transcriber sit behind interfaces with fakes for tests.
- Every change comes with tests. Test media is generated synthetically by ffmpeg inside tests.
- **Never commit** footage, real transcripts, `.env` or secrets.
- Mark deferred shortcuts with a `shortcut:` comment.

## Teaching protocol (Mark is learning — follow it)
1. Before coding a step: state the goal, the files and the key concepts in 3–5 lines.
2. Keep each change small (≤ ~150 lines) and include its tests.
3. Mark runs the tests or command. Then explain the 2–3 key lines.
4. Check the box in PLAN.md. Mark commits.
5. One step per session; recommend `/clear` after it's done.

Read only the files the current step needs. Don't scan the whole repo.
