import serial
import threading

class SerialManager:
    def __init__(self, port: str, baudrate: int = 115200, timeout: float = 1.0):
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self._serial = None
        self._reader_thread = None
        self._stop_reader = threading.Event()

    def open(self) -> None:
        self._serial = serial.Serial(
            port = self.port,
            baudrate = self.baudrate,
            timeout = self.timeout,
        )

    def close(self) -> None:
        self.stop_reader()
        if self._serial is not None and self._serial.is_open:
            self._serial.close()

    def send_line(self, line: str) -> None:
        if self._serial is None or not self._serial.is_open:
            raise RuntimeError("Serial port is not open")

        self._serial.write((line.rstrip() + "\n").encode("utf-8"))

    def read_line(self) -> str | None:
        if self._serial is None or not self._serial.is_open:
            raise RuntimeError("Serial port is not open")

        raw = self._serial.readline()
        if not raw:
            return None

        return raw.decode("utf-8", errors = "replace").strip()

    def start_reader(self, callback) -> None:
        if self._serial is None or not self._serial.is_open:
            raise RuntimeError("Serial port is not open")
        if self._reader_thread is not None and self._reader_thread.is_alive():
            return

        self._stop_reader.clear()

        def read_loop() -> None:
            while not self._stop_reader.is_set():
                line = self.read_line()
                if line:
                    callback(line)

        self._reader_thread = threading.Thread(
            target = read_loop,
            name = "gateway-serial-reader",
            daemon = True,
        )
        self._reader_thread.start()

    def stop_reader(self) -> None:
        self._stop_reader.set()
        if self._reader_thread is not None:
            self._reader_thread.join(timeout = 0.5)
