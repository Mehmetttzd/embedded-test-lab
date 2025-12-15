import pytest
from pytest_bdd import scenarios, given, when, then, parsers

from src.host_client import HostClient

scenarios("features/device_behavior.feature")
pytestmark = pytest.mark.bdd


@pytest.fixture
def context():
    return {}


@pytest.fixture
def dev(context):
    client = HostClient()
    context["dev"] = client
    yield client
    client.close()


@given("the device simulator is running")
def device_sim_running(sim_server, context):
    context["sim"] = sim_server


@when("I connect to the device")
def connect_to_device(dev):
    dev.connect()


@when(parsers.parse("I set the device mode to {mode}"))
def set_device_mode(context, mode):
    context["dev"].set_mode(mode)


@then("ping should return PONG")
def ping_should_return_pong(context):
    assert context["dev"].ping() == "PONG"


@then("the temperature reading should be between 20 and 30")
def temp_should_be_in_range_20_30(context):
    temp = context["dev"].read_temp()
    assert 20.0 <= temp <= 30.0


@then("stopping the device should return OK")
def stopping_device_should_return_ok(context):
    assert context["dev"].stop_device() == "OK"
