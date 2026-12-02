import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

_START = re.compile(r"silence_start: (-?[\d.]+)")
_END = re.compile(r"silence_end: ([\d.]+)")


@dataclass(frozen=True)
class Segment:
    start: float  # seconds
    end: float


def parse_silences(stderr: str, duration: float | None = None) -> list[Segment]:
    """Turn ffmpeg silencedetect output into segments (pure, no I/O)."""
    segments: list[Segment] = []
    start: float | None = None
    for line in stderr.splitlines():
        if m := _START.search(line):
            start = max(0.0, float(m.group(1)))  # ffmpeg can report tiny negatives
        elif (m := _END.search(line)) and start is not None:
            segments.append(Segment(start, float(m.group(1))))
            start = None
    if start is not None and duration is not None:  # file ended while still silent
        segments.append(Segment(start, duration))
    return segments


def detect_silences(
    path: Path, noise_db: int = -30, min_duration: float = 0.5
) -> list[Segment]:
    """Run ffmpeg silencedetect on a file's audio and return the quiet stretches."""
    result = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-i",
            str(path),
            "-af",
            f"silencedetect=noise={noise_db}dB:d={min_duration}",
            "-vn",
            "-f",
            "null",
            "-",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return parse_silences(result.stderr)
