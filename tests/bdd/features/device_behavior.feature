Feature: Device behavior over host connection

  Scenario: Device responds to ping
    Given the device simulator is running
    When I connect to the device
    Then ping should return PONG

  Scenario: Safe mode temperature is within range
    Given the device simulator is running
    When I connect to the device
    And I set the device mode to SAFE
    Then the temperature reading should be between 20 and 30

  Scenario: Device can be stopped
    Given the device simulator is running
    When I connect to the device
    Then stopping the device should return OK
