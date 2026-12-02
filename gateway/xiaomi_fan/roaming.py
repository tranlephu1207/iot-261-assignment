"""Follow the fan to a new LAN address when it stops answering at the old one."""

from collections.abc import Callable
import logging
import time
from typing import TypeVar

from xiaomi_fan.device import FanError, FanUnreachable
from xiaomi_fan.link import Fan


LOG = logging.getLogger("xiaomi-fan")
Result = TypeVar("Result")


class RoamingFan:
    def __init__(
        self,
        open_at: Callable[[str], Fan],
        scan: Callable[[], list[str]],
        ip: str | None,
        rescan_interval_s: float,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._open_at = open_at
        self._scan = scan
        self._ip = ip
        self._fan = open_at(ip) if ip else None
        self._rescan_interval_s = rescan_interval_s
        self._clock = clock
        self._last_scan: float | None = None

    def read_power(self) -> bool:
        return self._call(lambda fan: fan.read_power(), is_replayed=True)

    def set_power(self, on: bool) -> None:
        # Finding the fan again takes seconds, by which time the request behind this
        # command may have been answered as failed; a pending one is simply sent again.
        self._call(lambda fan: fan.set_power(on), is_replayed=False)

    def _call(self, operation: Callable[[Fan], Result], is_replayed: bool) -> Result:
        failure = FanUnreachable("Fan address is not known yet")
        if self._fan is not None:
            try:
                return operation(self._fan)
            except FanUnreachable as error:
                failure = error
        fan = self._relocate()
        if fan is None or not is_replayed:
            raise failure
        return operation(fan)

    def _relocate(self) -> Fan | None:
        now = self._clock()
        if self._last_scan is not None and now - self._last_scan < self._rescan_interval_s:
            return None
        self._last_scan = now
        try:
            hosts = self._scan()
        except OSError as error:
            LOG.warning("Could not scan the LAN for the fan: %s", error)
            return None
        for host in hosts:
            if host == self._ip:
                continue
            candidate = self._open_at(host)
            try:
                candidate.read_power()
            except FanError:
                continue
            LOG.info("Fan moved from %s to %s", self._ip or "an unknown address", host)
            self._ip = host
            self._fan = candidate
            return candidate
        LOG.info("Scan found %d miIO device(s), none of them the fan", len(hosts))
        return None
