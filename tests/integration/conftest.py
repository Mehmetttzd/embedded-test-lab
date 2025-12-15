import subprocess
import sys
import time
import socket
import pytest


HOST = "127.0.0.1"
PORT = 9999


def _wait_port(host: str, port: int, timeout_s: float = 3.0) -> bool:
    start = time.time()
    while time.time() - start < timeout_s:
        try:
            with socket.create_connection((host, port), timeout=0.2):
                return True
        except OSError:
            time.sleep(0.05)
    return False


@pytest.fixture(scope="function")
def sim_server():
    """
    Start the device simulator as a background process for each test.
    """
    proc = subprocess.Popen(
        [sys.executable, "device_sim/sim_server.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    if not _wait_port(HOST, PORT, timeout_s=3.0):
        # If it didn't start, show logs to help debugging
        out, err = proc.communicate(timeout=1)
        raise RuntimeError(f"Simulator did not start.\nSTDOUT:\n{out}\nSTDERR:\n{err}")

    yield proc

    # Try to terminate cleanly
    proc.terminate()
    try:
        proc.wait(timeout=2)
    except subprocess.TimeoutExpired:
        proc.kill()
