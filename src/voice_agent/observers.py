"""Pipecat observer đo latency tự động cho từng lượt hỏi đáp (Bài nâng cao C)."""

from __future__ import annotations

import time
from collections.abc import Callable

from loguru import logger
from pipecat.frames.frames import BotStartedSpeakingFrame, UserStoppedSpeakingFrame
from pipecat.observers.base_observer import BaseObserver, FramePushed

from .transcript import TranscriptLogger


class LatencyObserver(BaseObserver):
    """Đo khoảng thời gian từ ``UserStoppedSpeakingFrame`` tới ``BotStartedSpeakingFrame``."""

    def __init__(
        self,
        transcript: TranscriptLogger,
        *,
        clock: Callable[[], float] = time.monotonic,
        wall_clock: Callable[[], float] = time.time,
    ):
        super().__init__(observe_every_push=False)
        self._transcript = transcript
        self._clock = clock
        self._wall_clock = wall_clock
        self._user_stopped_at: float | None = None
        self._user_stopped_ts: float | None = None
        self._turn = 0

    async def on_push_frame(self, data: FramePushed) -> None:
        frame = data.frame
        if isinstance(frame, UserStoppedSpeakingFrame):
            self._user_stopped_at = self._clock()
            self._user_stopped_ts = self._wall_clock()
            return

        if isinstance(frame, BotStartedSpeakingFrame) and self._user_stopped_at is not None:
            latency_s = max(0.0, round(self._clock() - self._user_stopped_at, 3))
            stopped_ts = round(self._user_stopped_ts or self._wall_clock(), 3)
            started_ts = round(self._wall_clock(), 3)
            self._user_stopped_at = None
            self._user_stopped_ts = None
            self._turn += 1
            logger.info("Turn {} latency: {:.3f}s", self._turn, latency_s)
            self._transcript.write(
                "latency",
                f"turn {self._turn}: {latency_s:.3f}s",
                turn=self._turn,
                user_stopped_ts=stopped_ts,
                bot_started_ts=started_ts,
                latency_s=latency_s,
            )

