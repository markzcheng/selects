import subprocess
from pathlib import Path

import pytest

from selects.pipeline.scenes import detect_scenes


def test_detects_hard_cut(tmp_path: Path) -> None:
    path = tmp_path / "cut.mp4"  # 2 s red, then 2 s blue: one cut at 2.0 s
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "color=red:size=320x240:rate=30:duration=2",
            "-f",
            "lavfi",
            "-i",
            "color=blue:size=320x240:rate=30:duration=2",
            "-filter_complex",
            "[0][1]concat=n=2:v=1:a=0",
            "-c:v",
            "libx264",
            str(path),
        ],
        check=True,
    )
    assert detect_scenes(path) == [pytest.approx(2.0, abs=0.1)]


def test_no_cut_in_single_scene(clip: Path) -> None:
    assert detect_scenes(clip) == []
