"""Keep the blocking fan I/O on its own thread: send commands, poll the state."""

from collections.abc import Callable
import logging
import queue
import threading
import time
from typing import Protocol

from xiaomi_fan.device import FanError


LOG = logging.getLogger("xiaomi-fan")


class Fan(Protocol):
    def read_power(self) -> bool: ...

    def set_power(self, on: bool) -> None: ...


class FanLink:
    def __init__(
        self,
        fan: Fan,
        on_state: Callable[[bool], None],
        stop: threading.Event,
        poll_s: float,
        retry_s: float,
        max_command_age_s: float,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._fan = fan
        self._on_state = on_state
        self._stop = stop
        self._poll_s = poll_s
        self._retry_s = retry_s
        self._max_command_age_s = max_command_age_s
        self._clock = clock
        self._commands: queue.Queue[tuple[bool, float]] = queue.Queue()
        self._is_reachable = True

    def request(self, on: bool) -> None:
        self._commands.put((on, self._clock()))

    def run(self) -> None:
        while not self._stop.is_set():
            self.step(self._next_command())

    def step(self, desired: bool | None) -> None:
        is_sent = False
        try:
            power = self._fan.read_power()
            # The fan beeps on every command, and the cloud repeats setFan for each reading.
            if desired is not None and power != desired:
                self._fan.set_power(desired)
                is_sent = True
                power = self._fan.read_power()
        except FanError as error:
            if is_sent:
                LOG.warning("Fan accepted power=%s but its state could not be read back", desired)
            if self._is_reachable:
                LOG.warning("Fan is unreachable: %s", error)
            self._is_reachable = False
            return
        if not self._is_reachable:
            LOG.info("Fan is reachable again")
        self._is_reachable = True
        self._on_state(power)
        if desired is not None and power != desired:
            self._stop.wait(self._retry_s)

    def _next_command(self) -> bool | None:
        try:
            newest = self._commands.get(timeout=self._poll_s)
        except queue.Empty:
            return None
        while True:
            try:
                newest = self._commands.get_nowait()
            except queue.Empty:
                break
        desired, queued_at = newest
        if self._clock() - queued_at > self._max_command_age_s:
            LOG.warning("Dropped power=%s: its request had already timed out", desired)
            return None
        return desired
