import pytest
from src.host_client import HostClient


@pytest.mark.integration
def test_device_ping(sim_server):
    with HostClient() as dev:
        assert dev.ping() == "PONG"


@pytest.mark.integration
def test_device_safe_mode_temp_range(sim_server):
    with HostClient() as dev:
        assert dev.set_mode("SAFE") == "SAFE"
        temp = dev.read_temp()
        # SAFE mode in simulator gives 20..30
        assert 20.0 <= temp <= 30.0


@pytest.mark.integration
def test_device_stop(sim_server):
    with HostClient() as dev:
        assert dev.stop_device() == "OK"
