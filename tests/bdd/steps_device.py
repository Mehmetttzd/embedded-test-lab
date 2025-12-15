import pytest
from pytest_bdd import given, when, then, parsers

from src.host_client import HostClient


# Reuse the integration fixture that starts the simulator
# (PyTest will find it from tests/integration/conftest.py)
@pytest.fixture
def context():
    return {}


@given("the device simulator is running")
def device_sim_running(sim_server, context):
    # sim_server fixture ensures the simulator process is up
    context["sim"] = sim_server


@when("I connect to the device")
def connect_to_device(context):
    dev = HostClient()
    dev.connect()
    context["dev"] = dev


@when(parsers.parse("I set the device mode to {mode}"))
def set_device_mode(context, mode):
    context["dev"].set_mode(mode)


@then("ping should return PONG")
def ping_should_return_pong(context):
    assert context["dev"].ping() == "PONG"
    context["dev"].close()


@then(parsers.parse("the temperature reading should be between {low:f} and {high:f}"))
def temp_should_be_in_range(context, low, high):
    temp = context["dev"].read_temp()
    assert low <= temp <= high
    context["dev"].close()


@then("stopping the device should return OK")
def stopping_device_should_return_ok(context):
    assert context["dev"].stop_device() == "OK"
    context["dev"].close()
