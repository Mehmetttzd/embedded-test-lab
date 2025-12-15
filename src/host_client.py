import socket
import logging
from typing import Optional, Tuple

from src.parser import parse_kv_line
from src.validation import validate_temp_c, validate_status, validate_err_code


class HostClient:
    """
    Host-side controller that connects to a firmware target and reads line-based output.
    Uses TCP here to emulate UART/serial-like behavior.
    """

    def __init__(self, host: str = "127.0.0.1", port: int = 9999, timeout: float = 2.0):
        self.host = host
        self.port = port
        self.timeout = timeout
        self._sock: Optional[socket.socket] = None
        self._file = None  # text-mode file wrapper for readline()
        self.log = logging.getLogger("host")

    def connect(self) -> None:
        self.log.info("Connecting to %s:%s", self.host, self.port)
        self._sock = socket.create_connection((self.host, self.port), timeout=self.timeout)
        self._sock.settimeout(self.timeout)

        # Text wrapper gives us clean line-based reads
        self._file = self._sock.makefile("r", encoding="utf-8", newline="\n")

        # Read initial status line (expected from our simulator)
        key, value = self.read_kv()
        self.log.info("Initial status: %s=%s", key, value)
        if key != "STATUS" or not validate_status(value):
            raise RuntimeError(f"Bad initial status from device: {key}={value}")

    def close(self) -> None:
        try:
            if self._file:
                self._file.close()
        finally:
            self._file = None
            if self._sock:
                self._sock.close()
            self._sock = None

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()

    def send(self, text: str) -> None:
        if not self._sock:
            raise RuntimeError("Not connected")
        self.log.debug("SEND: %s", text.strip())
        payload = (text.strip() + "\n").encode("utf-8")
        self._sock.sendall(payload)

    def read_line(self) -> str:
        if not self._file:
            raise RuntimeError("Not connected")
        line = self._file.readline()
        if not line:
            raise RuntimeError("Device disconnected")
        line = line.strip()
        self.log.debug("RECV: %s", line)
        return line

    def read_kv(self) -> Tuple[str, str]:
        """
        Read lines until we get a valid KEY=VALUE. Ignore empty/noisy lines.
        """
        while True:
            line = self.read_line()
            if not line:
                continue
            try:
                return parse_kv_line(line)
            except ValueError:
                # ignore non key=value noise
                continue

    def cmd_expect_kv(self, cmd: str, expected_key: str) -> Tuple[str, str]:
        """
        Send a command, then read KV lines until the expected key appears.
        Robust against streaming TEMP/ERR lines.
        """
        self.send(cmd)
        for _ in range(50):  # safety: avoid infinite waits
            key, value = self.read_kv()
            if key == expected_key:
                return key, value
        raise TimeoutError(f"Did not receive expected key '{expected_key}' after command '{cmd}'")

    # Convenience methods that mirror real test actions

    def ping(self) -> str:
        # Simulator answers "PONG" as a plain line (not KV), so handle that.
        self.send("PING")
        for _ in range(100):  # safety
            line = self.read_line()
            if line == "PONG":
                return "PONG"
        raise TimeoutError("Did not receive PONG")

    def set_mode(self, mode: str) -> str:
        _, value = self.cmd_expect_kv(f"SET_MODE {mode}", "MODE")
        return value

    def read_temp(self) -> float:
        _, value = self.cmd_expect_kv("READ_TEMP", "TEMP")
        if not validate_temp_c(value):
            raise RuntimeError(f"Invalid temperature from device: {value}")
        return float(value)

    def read_err(self) -> int:
        key, value = self.read_kv()
        if key != "ERR" or not validate_err_code(value):
            raise RuntimeError(f"Invalid ERR code: {key}={value}")
        return int(value)

    def stop_device(self) -> str:
        _, value = self.cmd_expect_kv("STOP", "STOP")
        return value
