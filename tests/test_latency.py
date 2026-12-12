from __future__ import annotations

import json
import subprocess
import sys
from unittest.mock import MagicMock

from pipecat.frames.frames import BotStartedSpeakingFrame, UserStoppedSpeakingFrame
from pipecat.observers.base_observer import FramePushed
from pipecat.processors.frame_processor import FrameDirection

from voice_agent.cli import main as cli_main
from voice_agent.observers import LatencyObserver
from voice_agent.transcript import TranscriptLogger, extract_latencies, summarize_latencies


def _push(frame) -> FramePushed:
    proc = MagicMock()
    return FramePushed(
        source=proc,
        destination=proc,
        frame=frame,
        direction=FrameDirection.DOWNSTREAM,
        timestamp=0,
    )


async def test_latency_observer_records_turns_and_ignores_greeting(tmp_path):
    ticks = iter([10.0, 11.25, 20.0, 20.8])
    log = TranscriptLogger("lat1", log_dir=tmp_path)
    obs = LatencyObserver(log, clock=lambda: next(ticks), wall_clock=lambda: 1000.0)

    # Greeting xảy ra trước khi người dùng nói -> không ghi latency.
    await obs.on_push_frame(_push(BotStartedSpeakingFrame()))
    assert extract_latencies(log.path) == []

    # Lượt 1: 11.25 - 10.0 = 1.25s
    await obs.on_push_frame(_push(UserStoppedSpeakingFrame()))
    await obs.on_push_frame(_push(BotStartedSpeakingFrame()))

    # Lượt 2: 20.8 - 20.0 = 0.8s
    await obs.on_push_frame(_push(UserStoppedSpeakingFrame()))
    await obs.on_push_frame(_push(BotStartedSpeakingFrame()))

    assert extract_latencies(log.path) == [1.25, 0.8]


def test_summarize_latencies_computes_avg_and_p90():
    stats = summarize_latencies([1.0, 1.2, 1.4, 1.6, 2.0])
    assert stats["count"] == 5
    assert stats["avg_s"] == 1.44
    assert stats["p90_s"] == 1.84
    assert stats["min_s"] == 1.0
    assert stats["max_s"] == 2.0

    empty = summarize_latencies([])
    assert empty["count"] == 0 and empty["avg_s"] == 0.0 and empty["p90_s"] == 0.0


def test_cli_latency_command_with_glob(tmp_path, capsys):
    f1 = tmp_path / "transcript-a.jsonl"
    f2 = tmp_path / "transcript-b.jsonl"
    f1.write_text(
        json.dumps({"role": "latency", "latency_s": 1.0}) + "\n",
        encoding="utf-8",
    )
    f2.write_text(
        json.dumps({"role": "latency", "latency_s": 2.0}) + "\n",
        encoding="utf-8",
    )
    rc = cli_main(["latency", str(tmp_path / "transcript-*.jsonl")])
    out = capsys.readouterr().out
    assert rc == 0
    assert "trung bình=1.500s" in out
    assert "p90=1.900s" in out


def test_cli_latency_returns_error_when_missing_files(tmp_path):
    proc = subprocess.run(
        [sys.executable, "-m", "voice_agent.cli", "latency", str(tmp_path / "missing-*.jsonl")],
        capture_output=True,
    )
    assert proc.returncode == 1

