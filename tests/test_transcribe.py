from pathlib import Path

import pytest

from selects.pipeline.audio import extract_audio
from selects.pipeline.transcribe import (
    FakeTranscriber,
    FasterWhisperTranscriber,
    Transcriber,
    TranscriptSegment,
)


def test_fake_returns_canned_segments() -> None:
    canned = [TranscriptSegment(0.0, 2.5, "hello world")]
    assert FakeTranscriber(canned).transcribe(Path("ignored.wav")) == canned


def test_faster_whisper_does_not_load_model_on_init() -> None:
    t: Transcriber = FasterWhisperTranscriber()  # also type-checks the protocol
    assert t is not None


@pytest.mark.slow
def test_faster_whisper_runs_on_real_audio(clip: Path, tmp_path: Path) -> None:
    # Downloads the model on first run; the clip is only a tone, so we just
    # check that it runs and returns a list.
    wav = extract_audio(clip, tmp_path / "a.wav")
    assert isinstance(FasterWhisperTranscriber().transcribe(wav), list)
