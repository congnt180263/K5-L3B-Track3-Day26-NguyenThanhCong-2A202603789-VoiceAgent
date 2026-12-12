"""Ghi transcript hội thoại ra JSONL — dùng để đánh giá (docs/EVALUATION.md)."""

from __future__ import annotations

import json
import time
from pathlib import Path

from .config import PROJECT_ROOT

LOG_DIR = PROJECT_ROOT / "logs"


class TranscriptLogger:
    """Mỗi dòng: {"ts", "session", "role", "text", ...extra}. Không ghi audio, không ghi key."""

    def __init__(self, session_id: str, log_dir: Path = LOG_DIR):
        self.session_id = session_id
        log_dir.mkdir(parents=True, exist_ok=True)
        self.path = log_dir / f"transcript-{session_id}.jsonl"

    def write(self, role: str, text: str | None, **extra: object) -> None:
        if not text:
            return
        record = {
            "ts": round(time.time(), 3),
            "session": self.session_id,
            "role": role,
            "text": text,
            **extra,
        }
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def read_transcript(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def extract_latencies(path: Path) -> list[float]:
    """Lấy danh sách latency_s (giây) từ các bản ghi ``role == 'latency'``."""
    if not path.is_file():
        return []
    return [
        float(row["latency_s"])
        for row in read_transcript(path)
        if row.get("role") == "latency" and isinstance(row.get("latency_s"), (int, float))
    ]


def percentile(values: list[float], p: float) -> float:
    """Tính phân vị p (0..1) theo nội suy tuyến tính trên dãy đã sắp xếp."""
    if not values:
        return 0.0
    ordered = sorted(values)
    pos = (len(ordered) - 1) * p
    lo = int(pos)
    hi = min(lo + 1, len(ordered) - 1)
    frac = pos - lo
    return ordered[lo] * (1.0 - frac) + ordered[hi] * frac


def summarize_latencies(values: list[float]) -> dict[str, float | int]:
    """Tổng hợp số lượt, trung bình, p90, min và max."""
    if not values:
        return {"count": 0, "avg_s": 0.0, "p90_s": 0.0, "min_s": 0.0, "max_s": 0.0}
    return {
        "count": len(values),
        "avg_s": round(sum(values) / len(values), 3),
        "p90_s": round(percentile(values, 0.9), 3),
        "min_s": round(min(values), 3),
        "max_s": round(max(values), 3),
    }
