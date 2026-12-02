import subprocess
from pathlib import Path


def extract_audio(src: Path, dst: Path) -> Path:
    """Write a 16 kHz mono WAV (the format Whisper expects)."""
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            str(src),
            "-vn",
            "-ac",
            "1",
            "-ar",
            "16000",
            str(dst),
        ],
        check=True,
    )
    return dst
