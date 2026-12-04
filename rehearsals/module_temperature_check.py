"""Standalone OT-2 temperature checkout for the dummy rehearsal."""
from opentrons import protocol_api

metadata = {"protocolName": "Module temperature checkout (dummy)"}
requirements = {"robotType": "OT-2", "apiLevel": "2.19"}


def add_parameters(parameters):
    parameters.add_str(
        variable_name="module_bay", display_name="Module to exercise",
        description="Run one module at a time.",
        choices=[{"display_name": "Bay 9 active cooling", "value": "9"},
                 {"display_name": "Bay 10 passive cooling", "value": "10"}],
        default="9",
    )
    parameters.add_int(
        variable_name="heat_c", display_name="Heating target",
        description="Module sensor target.", minimum=37, maximum=95,
        default=37, unit="°C",
    )
    parameters.add_int(
        variable_name="cool_c", display_name="Bay 9 cooling target",
        description="Active cooling endpoint for bay 9 only.", minimum=4,
        maximum=30, default=20, unit="°C",
    )


def run(protocol: protocol_api.ProtocolContext):
    settings = protocol.params
    if settings.module_bay == "9":
        module = protocol.load_module("temperature module gen2", "9")
        protocol.pause("Confirm heat-rated dummy load in bay 9 and check both targets.")
        try:
            module.set_temperature(settings.heat_c)
            module.set_temperature(settings.cool_c)
        finally:
            module.deactivate()
    else:
        shaker = protocol.load_module("heaterShakerModuleV1", "10")
        protocol.pause("Confirm heat-rated dummy load and adapter in bay 10.")
        shaker.close_labware_latch()
        try:
            shaker.set_and_wait_for_temperature(settings.heat_c)
        finally:
            shaker.deactivate_heater()
        protocol.pause("Bay 10 cools passively. Check the measured temperature before handling.")
