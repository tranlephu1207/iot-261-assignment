"""Find miIO devices on the LAN by broadcasting the protocol's hello packet."""

from collections.abc import Callable
import socket
import time


MIIO_PORT = 54321
MIIO_MAGIC = bytes.fromhex("2131")
HELLO = bytes.fromhex("21310020" + "ff" * 28)
HELLO_REPEATS = 3
MAX_PACKET_BYTES = 1024


def find_miio_hosts(
    timeout_s: float, open_socket: Callable[..., socket.socket] = socket.socket
) -> list[str]:
    hosts: list[str] = []
    with open_socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        for _ in range(HELLO_REPEATS):
            sock.sendto(HELLO, ("<broadcast>", MIIO_PORT))
        deadline = time.monotonic() + timeout_s
        while (remaining := deadline - time.monotonic()) > 0:
            sock.settimeout(remaining)
            try:
                data, address = sock.recvfrom(MAX_PACKET_BYTES)
            except TimeoutError:
                break
            if data.startswith(MIIO_MAGIC) and address[0] not in hosts:
                hosts.append(address[0])
    return hosts
