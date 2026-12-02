# Architecture Decision Records

Every significant choice gets an entry: **Context → Options → Decision → Tradeoffs → Interview explanation**.
Each entry is short. If you can't explain a decision in the last section, it isn't understood yet.

Status values: `accepted`, `superseded by ADR-xxx`, `proposed`.

---

## ADR-001: Python 3.12 + FastAPI + Pydantic v2, managed with uv
**Status:** accepted · 2026-12-01

**Context.** One language for the API, worker and CLI. I already know Python, FastAPI, ffmpeg and Whisper from CaptionGenerator and CutCuration. The Mac has Python 3.14.

**Options.**
- Python/FastAPI: familiar, best ecosystem for media/ML.
- Go: fast single binary, but no Whisper or PySceneDetect ecosystem.
- TypeScript/Node: one language with a web UI, but weak for media/ML.

**Decision.** Python **3.12** with FastAPI + Pydantic v2. Use `uv` for the Python version, the virtualenv and the lockfile; `ruff` for lint and format; `pyright` for types; `pytest` for tests.

**Tradeoffs.** Python is slower than Go, but the real work happens in ffmpeg and Whisper, which are native code. 3.12 rather than 3.14 because compiled ML wheels (ctranslate2 / faster-whisper) lag new Python releases. `uv` is newer than pip/poetry, but it is much faster and gives a reproducible lockfile.

**Interview explanation.** "The bottleneck is ffmpeg and the speech model, not Python, so I chose the language with the best media/ML ecosystem and made it strict with type checking, a lockfile and CI."

---

## ADR-002: Job queue built on Postgres with `FOR UPDATE SKIP LOCKED`
**Status:** accepted · 2026-12-01

**Context.** Processing a clip takes from seconds to minutes. It has to run outside the HTTP request, survive worker crashes, and retry failures. Volume is small (tens of clips a week).

**Options.**
- Redis + Celery/RQ/arq: popular, but adds a second datastore and Celery is complex.
- A managed queue (SQS, Cloud Tasks): reliable, but ties the project to a cloud vendor and makes local dev harder.
- **A Postgres `jobs` table** claimed with `SELECT … FOR UPDATE SKIP LOCKED`.

**Decision.** A Postgres queue written by hand (~150 lines). A job moves through `queued → running → succeeded | failed(retry) → dead`. Each claim sets `locked_until` (a lease); the worker renews it with a heartbeat. A job whose lease has expired can be claimed again. Failures retry with exponential backoff up to `max_attempts`, and then the job becomes `dead`.

**Tradeoffs.**
- \+ One less piece of infrastructure.
- \+ The job is enqueued **in the same transaction** as the clip row, so a clip can never exist without its job, or the other way round.
- \+ Jobs can be inspected with SQL.
- − Doesn't scale to thousands of jobs a second, which this project will never need.
- − Lease and retry logic has to be written and tested by hand.
- Delivery is **at-least-once**, so pipeline steps must be idempotent: rerunning a job overwrites the same artifact keys.

**Interview explanation.** "`SKIP LOCKED` lets several workers each grab a different row without blocking each other. Leases handle workers that crash, and idempotent steps make at-least-once delivery safe. I have a test where two workers race for jobs and no job is ever claimed twice."

---

## ADR-003: SQLAlchemy 2.0 + Alembic
**Status:** accepted · 2026-12-01

**Context.** A few tables (`clips`, `jobs`, `artifacts`, later `llm_calls`, `eval_runs`). The schema will change between phases.

**Options.** Raw psycopg SQL; SQLAlchemy 2.0 (typed ORM/Core); SQLModel.

**Decision.** SQLAlchemy 2.0 with typed `Mapped[]` models, and Alembic for migrations. The queue's claim query is written as explicit SQL so the locking behavior is visible.

**Tradeoffs.** More boilerplate than SQLModel. In return: the industry-standard tool, versioned schema changes, and migrations that run automatically on deploy.

**Interview explanation.** "Schema changes are versioned migrations that run on deploy, never hand edits to production. I use the ORM for CRUD and plain SQL where the locking semantics matter."

---

## ADR-004: Object storage behind a `Storage` interface; direct uploads with presigned URLs
**Status:** accepted · 2026-12-01

**Context.** Video files are large. Sending them through the API server ties up its workers and memory.

**Options.** Upload through the API; store on local disk; S3-compatible storage with presigned URLs.

**Decision.** A `Storage` protocol with three implementations: `S3Storage` (boto3, pointed at **MinIO** locally and **Cloudflare R2** in production) and `MemoryStorage` for tests. The API hands out a **presigned PUT URL**, the client uploads directly, then the client calls `POST /clips/{id}/uploaded`.

Key layout:
- `uploads/{clip_id}/proxy.mp4`
- `artifacts/{clip_id}/{transcript.json, captions.srt, analysis.json, markers.fcpxml}`

**Tradeoffs.** Uploading takes two steps, and the client must report when it's done. R2 charges nothing for egress, but it is a smaller provider than AWS. Because the code only speaks the S3 API, switching providers means changing configuration, not code.

**Interview explanation.** "The API only authorizes uploads. The bytes go straight to object storage, so the API stays small and cheap no matter how big the files are."

---

## ADR-005: Upload a client-side proxy, not the original footage
**Status:** accepted · 2026-12-01

**Context.** One minute of 4K iPhone/camera footage is hundreds of MB. Transcription only needs audio, and scene detection works fine at low resolution.

**Options.** Upload originals; upload extracted audio only (no scene detection on the server); **upload a 720p low-bitrate proxy**.

**Decision.** The CLI runs ffmpeg locally to make a 720p H.264 proxy (keeping the audio and the exact timing) and uploads that. Generated FCPXML refers to the **original file path on the Mac**, so FCP links to the full-quality media.

**Tradeoffs.**
- \+ About 95% less upload and storage, and a lighter worker.
- − The client needs ffmpeg installed, which is fine for a single-user Mac tool.
- − The proxy has to keep the original's timing: the same frame rate and start time. A test checks that the two durations match.

**Interview explanation.** "The server never needs full-resolution pixels, so I push the transcode to the edge. That cuts upload size by about 20× without losing any timing accuracy."

---

## ADR-006: `Transcriber` interface; local faster-whisper in dev, hosted Whisper API in prod
**Status:** accepted · 2026-12-01

**Context.** Transcription is the heaviest step. The Mac (M2, 8 GB) can run small Whisper models. A cheap cloud VM running a model on CPU is slow and needs a lot of RAM.

**Options.**
- Local model everywhere: free, but needs a large prod instance.
- Hosted API everywhere: costs fractions of a cent per minute, but needs a network connection and costs money in dev.
- **Both, behind one interface.**

**Decision.** A `Transcriber` protocol that returns segments with word timestamps, with three implementations:
- `FasterWhisperTranscriber` (local, used in dev)
- `HostedWhisperTranscriber` (used in prod)
- `FakeTranscriber` (used in tests)

Configuration chooses which one runs.

**Tradeoffs.** Two implementations to maintain, and the two may produce slightly different output. A shared output schema and a shared test suite keep them consistent. Prod cost is roughly cents per *month* at this volume.

**Interview explanation.** "I compared what self-hosting costs in compute against the API price, and at my volume the API wins by orders of magnitude. The interface keeps that decision reversible and keeps tests fast and offline."

---

## ADR-007: ffmpeg `silencedetect` + PySceneDetect
**Status:** accepted · 2026-12-01

**Context.** Finding dead air and scene/shot changes.

**Options.** ffmpeg filters; a VAD model (e.g. Silero); Whisper gaps; PySceneDetect; a custom frame-diff.

**Decision.** `silencedetect` (configurable dB threshold and minimum duration), parsed from stderr into `Segment(start, end)` values, plus PySceneDetect's `ContentDetector`.

**Tradeoffs.** The silence detector only looks at volume, so cooking noise (a sizzle) counts as "not silent". Cross-checking against gaps in Whisper's word timings later can tighten this. The parsers are pure functions tested against captured output.

**Interview explanation.** "I used proven signal-processing tools first and kept the parsing separate and unit-tested. The LLM step (Phase 6) then reasons over those cheap signals instead of raw video."

---

## ADR-008: CLI first (Typer); server-rendered HTMX review UI later
**Status:** accepted · 2026-12-01

**Context.** The single user works in Final Cut Pro on a Mac. Proxies have to be made locally.

**Options.** A React SPA; a Jinja + HTMX UI; a CLI.

**Decision.** For the MVP, a Typer CLI: `selects process <clip>` (local only) and `selects submit <folder>` (through the service). For the review UI in Phase 8, Jinja templates + HTMX served by FastAPI, with no JS build tooling.

**Tradeoffs.** A CLI demos less well than a web UI. The README will include a GIF, and the Phase 8 UI covers the visual demo. Skipping a SPA keeps the project to one language and one deploy.

**Interview explanation.** "I built the interface around the real workflow: the files land next to the clips, ready to import into FCP. The UI comes in only where it's needed, to review AI decisions."

---

## ADR-009: Hosting — one image, two process types, managed Postgres + R2
**Status:** accepted · 2026-12-01 (re-check prices at deploy time)

**Context.** Personal project; target under $10/month; it must be really deployed and linkable.

**Options.** AWS (ECS/Lambda + RDS + S3): strong resume keywords, but expensive and complex. A VPS running Docker: cheap, but all the operations work is manual. **A PaaS (Fly.io or Railway) + Neon Postgres + R2.**

**Decision.** One Docker image run as two process types, `api` and `worker`, on a PaaS. Neon Postgres and Cloudflare R2 free tiers. Migrations run before the new version starts. Secrets live in the platform's secret store.

**Tradeoffs.** Fewer AWS keywords. In return: low cost and a small operations load. The S3 API and plain Postgres keep a later move to AWS simple, and the README will say so.

**Interview explanation.** "I chose the cheapest setup that still has the production qualities: separate api/worker processes, managed Postgres, object storage, automatic migrations and deploys from CI. Nothing in the code is tied to one vendor."

---

## ADR-010: LLM selects via the Claude API with structured output *(proposed, Phase 6)*
**Status:** proposed

**Context.** Proposing keep-segments, titles and a shot list from the transcript, silences and scenes.

**Decision (draft).** An `LLM` interface. Calls the Claude API with tool / JSON-schema structured output, validated with Pydantic and retried on schema failure. A cache keyed on content hash + prompt version. Each call logs model, prompt version, tokens, cost and latency to `llm_calls`. Finalize the model choice and prompt design when Phase 6 starts.

**Interview explanation.** *(fill in after Phase 7: tie it to the eval numbers)*

---

## ADR-011: Pre-commit hooks locally, GitHub Actions CI as the enforced gate
**Status:** accepted · 2026-12-01

**Context.** Code quality and "never commit footage or secrets" must hold without relying on memory.

**Options.** No automation; hooks only; CI only; both.

**Decision.** Both, split by speed. **Pre-commit** (ruff lint + format, large-file limit of 500 KB, private-key detection, file hygiene) runs fast on `git commit`. **CI** (GitHub Actions) runs on every push and PR on a clean machine: `uv sync --locked`, the same pre-commit hooks, `pyright`, `pytest`. Slow checks (types, tests) live only in CI so commits stay quick. CI will gain a Postgres service container (Phase 2) and a deploy job (Phase 5).

**Tradeoffs.** Hooks can be skipped locally (`--no-verify`), which is why CI repeats them. Hook versions are pinned in `.pre-commit-config.yaml` and can drift from the ruff version in `uv.lock`; low impact, updated with `pre-commit autoupdate`.

**Interview explanation.** "Local hooks give fast feedback; CI is the authoritative gate on a clean machine. A locked install in CI proves the project builds from scratch, not just on my laptop."
