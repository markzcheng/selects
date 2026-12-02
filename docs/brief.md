# Project Brief: Clip-to-Cut (working name)

## Problem
Editing short-form food videos (~1 minute, posted to Instagram, YouTube Shorts, and TikTok) in Final Cut Pro involves repetitive prep work: transcribing, captioning, finding dead air, choosing the best moments, and drafting titles and shot lists. This prep takes time before any creative editing starts.

## Goal
An async media-processing pipeline. Upload raw clips and get back:
- a transcript and an SRT caption file
- silence and scene-change detection
- (later) LLM-proposed keep-segments, titles, and a shot list
- (later) an FCPXML rough cut or marker set that Final Cut Pro can import

I use it on my own channel, so it has a real user and real results.

## MVP scope (target: ~20-25 hours)
1. Upload clips (direct-to-storage upload, not through the API server)
2. Queue a processing job per clip
3. Worker: extract audio (ffmpeg), transcribe (Whisper), detect silence and scene changes
4. Export SRT (and a simple FCPXML marker file if time allows)
5. Job status endpoint, plus a minimal UI or CLI to submit and check jobs
6. Deployed, with CI and tests

## After the MVP
- LLM step that proposes keep-segments, titles, and shot list (structured output, retries, cost and latency tracking)
- Eval harness: compare the tool's selected segments against my own final edits and report precision and recall
- Simple review UI for accepting or rejecting proposed cuts

## Non-goals
- Real-time or in-app editing
- Color grading
- Replacing Final Cut Pro (it stays the editor; this tool only produces inputs for it)
- Multi-user accounts and auth
- GPU infrastructure

## Success metrics
- Editing prep time per video, before vs after (record a baseline first)
- Number of real videos processed
- Eval accuracy of auto-selected segments against my final edits

## Engineering expectations
- Treat this as a portfolio-quality repo: README with an architecture diagram, a "design decisions and tradeoffs" section, tests, and CI
- Every significant architectural choice gets a short entry in `docs/decisions.md` (context, options considered, choice, tradeoffs)
- Never commit raw footage, transcripts of private content, or secrets

## Open questions (resolve in plan mode before coding)
- Language and framework for the API and worker
- Queue technology and local-dev story
- Where to run transcription (local model vs hosted API) and the cost tradeoff
- Storage layout and cleanup policy for large temporary files
- Hosting target and rough monthly budget
- Minimal UI vs CLI for the MVP
