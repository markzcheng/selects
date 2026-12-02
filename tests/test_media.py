from pathlib import Path

import pytest

from selects.pipeline.audio import extract_audio
from selects.pipeline.probe import probe
from selects.pipeline.proxy import make_proxy


def test_probe(clip: Path) -> None:
    info = probe(clip)
    assert info.duration == pytest.approx(2.0, abs=0.2)
    assert (info.width, info.height) == (1920, 1080)
    assert info.has_audio


def test_extract_audio_is_16k_mono(clip: Path, tmp_path: Path) -> None:
    wav = extract_audio(clip, tmp_path / "a.wav")
    # WAV header: channels at byte 22, sample rate at byte 24
    head = wav.read_bytes()[:44]
    assert int.from_bytes(head[22:24], "little") == 1
    assert int.from_bytes(head[24:28], "little") == 16000


def test_proxy_is_720p_same_duration(clip: Path, tmp_path: Path) -> None:
    p = probe(make_proxy(clip, tmp_path / "p.mp4"))
    assert p.height == 720
    assert p.duration == pytest.approx(probe(clip).duration, abs=0.2)
