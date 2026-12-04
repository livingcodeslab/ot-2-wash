from opentrons import protocol_api
from opentrons.types import Point


metadata = {
    "protocolName": "Bay 5 PBS transfer | alignment check",
    "description": "Bay 5 A1 to bay 10 A1. Room-temperature single refill with two visual checks in bay 8.",
}
requirements = {"robotType": "OT-2", "apiLevel": "2.19"}

PLATE_WIDTH_MM = 127.6
PLATE_LENGTH_MM = 85.4
DECK_RIM_MM = 20.3
A1_FROM_LEFT_MM = 15.0
A1_FROM_BACK_MM = 12.0
WELL_DIAMETER_MM = 15.6

STARTING_WATER_UL = 200
WASH_UL = 200
SOURCE_RESERVE_UL = 2000

# Each entry is (dispense midpoint Y, front-wall touch Y) from that well's
# programmed center. A1–A4 were checked on December 4, A5 on December 3.
TOUCH_OFF_Y_MM = {
    "A1": (-2.5, -10.275), "A2": (-2.5, -10.275),
    "A3": (-2.5, -10.275), "A4": (-2.5, -10.275),
    "A5": (-2.05, -9.575),
}


def plate_definition(rim_mm, depth_mm, span_x_mm, span_y_mm, placement, whole_plate, practice_columns=0):
    """Use the same module reference plane as an Opentrons combined adapter definition."""
    columns = practice_columns or (6 if whole_plate else 1)
    rows = "ABCD" if whole_plate else "A"
    ordering = [[f"{row}{column}" for row in rows] for column in range(1, columns + 1)]
    radius = WELL_DIAMETER_MM / 2
    if whole_plate and (
        span_x_mm / 5 <= WELL_DIAMETER_MM or span_y_mm / 3 <= WELL_DIAMETER_MM
        or A1_FROM_LEFT_MM + span_x_mm + radius > PLATE_WIDTH_MM
        or A1_FROM_BACK_MM + span_y_mm + radius > PLATE_LENGTH_MM
    ):
        raise ValueError("Check the measured A1 to A6 and A1 to D1 center distances.")

    if practice_columns and not (WELL_DIAMETER_MM < span_x_mm / 5 and A1_FROM_LEFT_MM + span_x_mm + radius <= PLATE_WIDTH_MM):
        raise ValueError("Enter the measured center distance A1 to A6.")

    wells = {}
    for column_index, column in enumerate(ordering):
        for row_index, well_name in enumerate(column):
            wells[well_name] = {
                "shape": "circular",
                "diameter": WELL_DIAMETER_MM,
                "depth": depth_mm,
                "totalLiquidVolume": 1000,
                "x": A1_FROM_LEFT_MM + column_index * span_x_mm / 5,
                "y": PLATE_LENGTH_MM - A1_FROM_BACK_MM - row_index * span_y_mm / 3,
                "z": rim_mm - depth_mm,
            }

    # A new measurement produces a new definition identity for position offsets.
    geometry_id = "_".join(
        str(round(100 * v)) for v in (rim_mm, depth_mm, span_x_mm, span_y_mm)
    )
    label = "BioLite 24-well"
    if placement == "shaker":
        label += " with 96 Flat Bottom Heater-Shaker Adapter"
    return {
        "schemaVersion": 2,
        "namespace": "custom_beta",
        "version": 1,
        "brand": {"brand": "Thermo Scientific", "brandId": ["930186"]},
        "metadata": {
            "displayName": label,
            "displayCategory": "wellPlate",
            "displayVolumeUnits": "mL",
            "tags": [],
        },
        "parameters": {
            "format": "irregular",
            "isTiprack": False,
            "isMagneticModuleCompatible": False,
            "loadName": f"biolite_24_{placement}_{len(wells)}_{geometry_id}",
        },
        "dimensions": {
            "xDimension": PLATE_WIDTH_MM,
            "yDimension": PLATE_LENGTH_MM,
            "zDimension": rim_mm,
        },
        "cornerOffsetFromSlot": {"x": 0, "y": 0, "z": 0},
        "ordering": ordering,
        "groups": [{
            "wells": list(wells),
            "metadata": {"wellBottomShape": "flat"},
        }],
        "wells": wells,
    }


def confirm_shaker_idle(shaker):
    if shaker.current_speed != 0 or shaker.target_speed not in (None, 0):
        raise RuntimeError("Stop the Heater-Shaker and verify 0 rpm before pipetting.")
    if shaker.target_temperature is not None:
        raise RuntimeError("Deactivate Heater-Shaker heating before the water checkout.")


def dispense_and_blow_out(p300, volume, destination, rate=1.0, blowouts=1):
    p300.dispense(volume, destination, rate=rate)
    p300.blow_out(destination)
    for _ in range(1, blowouts):
        # Fraction dispenses are above the rim. Reload the blowout stroke with air.
        p300.prepare_to_aspirate()
        p300.blow_out(destination)


def touch_front_wall(protocol, p300, well, center_y, wall_y):
    inside = well.top(z=-1)
    midpoint = inside.move(Point(y=center_y))
    p300.move_to(midpoint, speed=3, force_direct=True)
    p300.move_to(inside.move(Point(y=wall_y)), speed=1, force_direct=True)
    protocol.delay(seconds=0.5)
    p300.move_to(midpoint, speed=1, force_direct=True)
    p300.move_to(well.top(z=10).move(Point(y=center_y)), speed=3, force_direct=True)


def dispense_to_plate(protocol, p300, volume, well):
    center_y, wall_y = TOUCH_OFF_Y_MM[well.well_name]
    center = Point(y=center_y)
    p300.move_to(well.top(z=10).move(center), speed=25)
    p300.flow_rate.blow_out = 92.86
    dispense_and_blow_out(p300, volume, well.top(z=2).move(center), rate=0.25, blowouts=3)
    touch_front_wall(protocol, p300, well, center_y, wall_y)



def run(protocol):
    shaker = protocol.load_module("heaterShakerModuleV1", "10")
    plate = shaker.load_labware_from_definition(plate_definition(26,17.5,96,0,"shaker",False,practice_columns=4))
    module = protocol.load_module("temperature module gen2","9")
    module.load_labware("opentrons_24_aluminumblock_nest_1.5ml_snapcap")["A1"]
    rack = protocol.load_labware("opentrons_96_filtertiprack_200ul","8")
    source = protocol.load_labware("opentrons_24_tuberack_nest_1.5ml_snapcap","5")["A1"]
    pip = protocol.load_instrument("p300_single_gen2","right",tip_racks=[rack])
    confirm_shaker_idle(shaker)
    shaker.close_labware_latch()
    tip = rack["B4"]
    pip.move_to(tip.top(12),speed=25)
    protocol.pause("Check bare nozzle centered over fresh B4 at 12 mm hover before pickup.")
    pip.pick_up_tip(tip)
    pip.move_to(tip.top(10),speed=20)
    protocol.pause("Visually verify one straight attached tip over B4 before traveling to bay 5.")
    pip.move_to(source.top(12),speed=30)
    protocol.pause("Inspect straight tip over the center of bay 5 A1; check open cap clearance.")
    pip.move_to(source.bottom(10),force_direct=True,speed=2)
    protocol.pause("Verify tip submerged at pickup depth, with side and bottom clearance.")
    pip.aspirate(150,source.bottom(10),rate=0.2)
    protocol.delay(seconds=2)
    pip.move_to(source.top(12),force_direct=True,speed=5)
    dispense_to_plate(protocol,pip,150,plate["A1"])
    pip.drop_tip()
