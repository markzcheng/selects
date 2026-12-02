from pathlib import Path

from scenedetect import ContentDetector, detect


def detect_scenes(path: Path, threshold: float = 27.0) -> list[float]:
    """Return the times (seconds) where a new scene starts, excluding 0.0.

    Higher threshold = fewer cuts found. 27 is PySceneDetect's default.
    """
    scenes = detect(str(path), ContentDetector(threshold=threshold))
    return [start.seconds for start, _ in scenes[1:]]
