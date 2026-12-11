import socket

import pytest

from xiaomi_fan.device import FanError, FanUnreachable
from xiaomi_fan.discovery import HELLO, MIIO_PORT, find_miio_hosts
from xiaomi_fan.roaming import RoamingFan


OLD_IP = "192.168.1.50"
NEW_IP = "192.168.1.77"
OTHER_DEVICE_IP = "192.168.1.20"
RESCAN_INTERVAL_S = 30.0
MIIO_REPLY = bytes.fromhex("21310020") + bytes(28)


class Clock:
    def __init__(self):
        self.now = 1_000.0

    def __call__(self):
        return self.now


class HostFan:
    def __init__(self, network, host):
        self._network = network
        self._host = host

    def read_power(self):
        return self._network.answer(self._host)

    def set_power(self, on):
        self._network.answer(self._host)
        self._network.power = on


class Network:
    """A LAN where the fan answers at one address and everything else stays silent."""

    def __init__(self, fan_ip, miio_hosts):
        self.fan_ip = fan_ip
        self.miio_hosts = miio_hosts
        self.power = False
        self.scans = 0
        self.scan_error = None
        self.refusal = None
        self.clock = Clock()

    def answer(self, host):
        if host != self.fan_ip:
            raise FanUnreachable(f"no answer from {host}")
        if self.refusal:
            raise self.refusal
        return self.power

    def scan(self):
        self.scans += 1
        if self.scan_error:
            raise self.scan_error
        return list(self.miio_hosts)

    def roaming_fan(self, ip):
        return RoamingFan(
            open_at=lambda host: HostFan(self, host),
            scan=self.scan,
            ip=ip,
            rescan_interval_s=RESCAN_INTERVAL_S,
            clock=self.clock,
        )


def test_uses_the_configured_address_without_scanning():
    network = Network(fan_ip=OLD_IP, miio_hosts=[OLD_IP])
    network.power = True

    assert network.roaming_fan(OLD_IP).read_power() is True
    assert network.scans == 0


def test_finds_the_fan_again_after_its_address_changed():
    network = Network(fan_ip=OLD_IP, miio_hosts=[OTHER_DEVICE_IP, NEW_IP])
    fan = network.roaming_fan(OLD_IP)
    fan.read_power()
    network.fan_ip = NEW_IP
    network.power = True

    assert fan.read_power() is True
    assert network.scans == 1


def test_keeps_using_the_new_address_without_scanning_again():
    network = Network(fan_ip=NEW_IP, miio_hosts=[NEW_IP])
    fan = network.roaming_fan(OLD_IP)
    fan.read_power()

    fan.read_power()

    assert network.scans == 1


def test_command_that_triggered_the_search_is_not_replayed_late():
    network = Network(fan_ip=NEW_IP, miio_hosts=[OTHER_DEVICE_IP, NEW_IP])

    with pytest.raises(FanUnreachable):
        network.roaming_fan(OLD_IP).set_power(True)

    assert network.power is False


def test_next_command_reaches_the_fan_at_its_new_address():
    network = Network(fan_ip=NEW_IP, miio_hosts=[OTHER_DEVICE_IP, NEW_IP])
    fan = network.roaming_fan(OLD_IP)
    with pytest.raises(FanUnreachable):
        fan.set_power(True)

    fan.set_power(True)

    assert network.power is True
    assert network.scans == 1


def test_finds_the_fan_when_no_address_is_configured():
    network = Network(fan_ip=NEW_IP, miio_hosts=[NEW_IP])
    network.power = True

    assert network.roaming_fan(None).read_power() is True


def test_stays_unreachable_when_no_device_accepts_the_token():
    network = Network(fan_ip=None, miio_hosts=[OTHER_DEVICE_IP])

    with pytest.raises(FanUnreachable):
        network.roaming_fan(OLD_IP).read_power()


def test_scans_at_most_once_per_interval_while_the_fan_is_missing():
    network = Network(fan_ip=None, miio_hosts=[])
    fan = network.roaming_fan(OLD_IP)

    for _ in range(3):
        with pytest.raises(FanUnreachable):
            fan.read_power()
    assert network.scans == 1

    network.clock.now += RESCAN_INTERVAL_S
    with pytest.raises(FanUnreachable):
        fan.read_power()
    assert network.scans == 2


def test_does_not_scan_when_the_fan_answers_with_a_refusal():
    network = Network(fan_ip=OLD_IP, miio_hosts=[OLD_IP])
    network.refusal = FanError("Fan refused set_properties with code -4003")

    with pytest.raises(FanError):
        network.roaming_fan(OLD_IP).set_power(True)
    assert network.scans == 0


def test_a_failed_scan_leaves_the_fan_unreachable():
    network = Network(fan_ip=NEW_IP, miio_hosts=[NEW_IP])
    network.scan_error = OSError("Network is down")

    with pytest.raises(FanUnreachable):
        network.roaming_fan(OLD_IP).read_power()


class FakeSocket:
    def __init__(self, packets):
        self._packets = list(packets)
        self.sent = []
        self.options = []

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def setsockopt(self, *option):
        self.options.append(option)

    def settimeout(self, _seconds):
        pass

    def sendto(self, data, address):
        self.sent.append((data, address))

    def recvfrom(self, _size):
        if not self._packets:
            raise TimeoutError
        return self._packets.pop(0)


def scan_with(packets):
    fake = FakeSocket(packets)
    hosts = find_miio_hosts(timeout_s=1, open_socket=lambda *_args: fake)
    return hosts, fake


def test_scan_broadcasts_the_miio_hello():
    _hosts, fake = scan_with([])

    assert (socket.SOL_SOCKET, socket.SO_BROADCAST, 1) in fake.options
    assert fake.sent
    assert set(fake.sent) == {(HELLO, ("<broadcast>", MIIO_PORT))}


def test_scan_lists_each_answering_miio_device_once():
    hosts, _fake = scan_with(
        [
            (MIIO_REPLY, (NEW_IP, MIIO_PORT)),
            (MIIO_REPLY, (NEW_IP, MIIO_PORT)),
            (MIIO_REPLY, (OTHER_DEVICE_IP, MIIO_PORT)),
        ]
    )

    assert hosts == [NEW_IP, OTHER_DEVICE_IP]


def test_scan_ignores_packets_that_are_not_miio():
    hosts, _fake = scan_with([(b"hello", ("192.168.1.9", 5353)), (b"", ("192.168.1.10", 1))])

    assert hosts == []
