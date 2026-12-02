from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol


@dataclass(frozen=True)
class TranscriptSegment:
    start: float  # seconds
    end: float
    text: str


class Transcriber(Protocol):
    """Anything that turns an audio file into timed text."""

    def transcribe(self, audio: Path) -> list[TranscriptSegment]: ...


class FakeTranscriber:
    """Returns canned segments and ignores the audio. For tests."""

    def __init__(self, segments: list[TranscriptSegment]) -> None:
        self._segments = segments

    def transcribe(self, audio: Path) -> list[TranscriptSegment]:
        return list(self._segments)


class FasterWhisperTranscriber:
    """Local Whisper via faster-whisper. The model loads on first use."""

    def __init__(self, model_size: str = "base") -> None:
        self._model_size = model_size
        self._model: Any = None

    def transcribe(self, audio: Path) -> list[TranscriptSegment]:
        if self._model is None:
            from faster_whisper import WhisperModel  # heavy import, so load lazily

            self._model = WhisperModel(self._model_size, compute_type="int8")
        segments, _info = self._model.transcribe(str(audio))
        return [TranscriptSegment(s.start, s.end, s.text.strip()) for s in segments]
