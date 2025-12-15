import sys
from pathlib import Path
import subprocess
import time
import socket
import pytest

# Add project root (embedded-test-lab) to Python path so "import src..." works
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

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
    Available to unit/integration/bdd tests.
    """
    proc = subprocess.Popen(
        [sys.executable, "device_sim/sim_server.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    if not _wait_port(HOST, PORT, timeout_s=3.0):
        out, err = proc.communicate(timeout=1)
        raise RuntimeError(f"Simulator did not start.\nSTDOUT:\n{out}\nSTDERR:\n{err}")

    yield proc

    proc.terminate()
    try:
        proc.wait(timeout=2)
    except subprocess.TimeoutExpired:
        proc.kill()

    # Grab remaining output for debugging
    out, err = proc.communicate(timeout=1)
    if out and out.strip():
        print("\n[sim_server STDOUT]\n" + out)
    if err and err.strip():
        print("\n[sim_server STDERR]\n" + err)
