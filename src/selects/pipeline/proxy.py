import subprocess
from pathlib import Path


def make_proxy(src: Path, dst: Path, height: int = 720) -> Path:
    """Make a small H.264 proxy. Timecodes are unchanged; only size shrinks."""
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            str(src),
            "-vf",
            f"scale=-2:{height}",  # -2 keeps aspect ratio, even width
            "-c:v",
            "libx264",
            "-crf",
            "28",
            "-preset",
            "veryfast",
            "-c:a",
            "aac",
            "-b:a",
            "96k",
            str(dst),
        ],
        check=True,
    )
    return dst
