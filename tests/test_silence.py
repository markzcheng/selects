import subprocess
from pathlib import Path

from selects.pipeline.silence import Segment, detect_silences, parse_silences

# Captured from a real ffmpeg run (1 s tone, then 2 s silence).
SAMPLE = """\
[silencedetect @ 0x600001318120] silence_start: 0.999909
[silencedetect @ 0x600001318120] silence_end: 3 | silence_duration: 2.000091
"""


def test_parse_pairs_start_and_end() -> None:
    assert parse_silences(SAMPLE) == [Segment(0.999909, 3.0)]


def test_parse_empty_output() -> None:
    assert parse_silences("") == []


def test_parse_trailing_open_silence_uses_duration() -> None:
    text = "[silencedetect @ 0x1] silence_start: 4.5\n"
    assert parse_silences(text, duration=6.0) == [Segment(4.5, 6.0)]


def test_detect_finds_gap_in_real_audio(tmp_path: Path) -> None:
    wav = tmp_path / "gap.wav"  # 1 s tone, then 2 s of silence
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "sine=frequency=440:duration=1,apad=pad_dur=2",
            str(wav),
        ],
        check=True,
    )
    [seg] = detect_silences(wav)
    assert abs(seg.start - 1.0) < 0.1
    assert abs(seg.end - 3.0) < 0.1
