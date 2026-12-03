"""Run the importable protocol with the Opentrons offline simulator."""
import ast
import io
from pathlib import Path
import unittest

from opentrons.simulate import simulate


PROTOCOL = Path(__file__).resolve().parents[1] / "ot2_biolite_24_water_rinse.py"
BENCH = {"depth_mm": 17.5, "stack_rim_mm": 26.0}
WATER = "A1 of Water and waste reservoir on slot 3"
WASTE = "A12 of Water and waste reservoir on slot 3"
PLATE_A1 = "A1 of BioLite 24-well with 96 Flat Bottom Heater-Shaker Adapter on Heater-Shaker Module GEN1 on slot 10"
TIPS = "Opentrons OT-2 96 Filter Tip Rack 200 µL on slot 8"


def simulate_commands(**settings):
    # simulate() uses parameter defaults. Substitute only the selected defaults
    # in an in-memory copy, leaving the run function and source file intact.
    tree = ast.parse(PROTOCOL.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            kwargs = {kw.arg: kw for kw in node.keywords}
            if "variable_name" in kwargs and "default" in kwargs:
                name = kwargs["variable_name"].value.value
                if name in settings:
                    kwargs["default"].value = ast.Constant(settings[name])
    data = io.BytesIO(ast.unparse(tree).encode())
    commands, _ = simulate(data, file_name=PROTOCOL.name)
    return [c["payload"] for c in commands]


def simulate_settings(**settings):
    return [c["text"] for c in simulate_commands(**settings)]


class TestProtocol(unittest.TestCase):
    def check_liquids(self, commands, expected):
        transfers = [s for s in commands if s.startswith(("Aspirating", "Dispensing"))]
        self.assertEqual(len(transfers), len(expected))
        for line, expected_transfer in zip(transfers, expected):
            self.assertEqual(line.split(" at ")[0], expected_transfer)

    def check_checkout(self, commands, first_tip):
        self.assertEqual(
            [s for s in commands if s.startswith("Picking up tip")],
            [f"Picking up tip from {first_tip} of {TIPS}"],
        )
        for line in commands:
            if line.startswith(("Moving", "Picking up", "Dropping", "Aspirating", "Dispensing")):
                self.assertNotRegex(line, r"\bon slot 1\b")
            self.assertFalse(line.startswith(("Setting Target Temperature of Heater-Shaker",
                                              "Setting Heater-Shaker to Shake",
                                              "Setting Temperature Module temperature")), line)

    def test_default_is_setup_only(self):
        commands = simulate_settings()
        self.check_liquids(commands, [])
        self.assertFalse(any(s.startswith("Picking up tip") for s in commands))

    def test_rinse_a1(self):
        for used, first_tip in [(False, "A1"), (True, "B1")]:
            with self.subTest(first_tip=first_tip):
                commands = simulate_settings(**BENCH, a1_tip_used=used)
                self.check_checkout(commands, first_tip)
                self.check_liquids(commands, [
                    f"Aspirating 200.0 uL from {WATER}", f"Dispensing 200.0 uL into {PLATE_A1}",
                    f"Aspirating 200.0 uL from {WATER}", f"Dispensing 200.0 uL into {PLATE_A1}",
                    f"Aspirating 200.0 uL from {PLATE_A1}", f"Dispensing 200.0 uL into {WASTE}",
                ])

    def test_final_drain_only(self):
        commands = simulate_settings(**BENCH, final_drain_only=True, final_drain_mm=17.0)
        self.check_checkout(commands, "C1")
        self.check_liquids(commands, [
            f"Aspirating 200.0 uL from {PLATE_A1}", f"Dispensing 200.0 uL into {WASTE}",
        ])

    def test_a5_droplet_check(self):
        commands = simulate_commands(**BENCH, practice="a5_touch", span_x_mm=96)
        text = [c["text"] for c in commands]
        plate_a5 = PLATE_A1.replace("A1 of", "A5 of")
        self.check_liquids(text, [f"Aspirating 200.0 uL from {WATER}",
                                  f"Dispensing 200.0 uL into {plate_a5}"])
        self.check_checkout(text, "A1")
        blows = [c for c in commands if c["text"].startswith("Blowing out")]
        self.assertEqual(len(blows), 3)
        self.assertTrue(all(c["text"].endswith(plate_a5) for c in blows))
        self.assertEqual(blows[0]["instrument"].flow_rate.blow_out, 92.86)

        dispense = next(c["location"].point for c in commands if c["text"].startswith("Dispensing"))
        moves = [c["location"].point for c in commands if c["text"].startswith("Moving")][-4:]
        # Displacements from the dispense point at the measured center, 2 mm above the rim.
        self.assertEqual([(round(p.x-dispense.x, 3), round(p.y-dispense.y, 3),
                           round(p.z-dispense.z, 3)) for p in moves],
                         [(0, 0, -3), (0, -7.525, -3), (0, 0, -3), (0, 0, 8)])
        self.assertIn("Inspect the attached tip", text[-2])
        self.assertTrue(text[-1].startswith("Dropping tip"))

    def test_shaken_fraction_rehearsal(self):
        commands = simulate_settings(**BENCH, practice="water_shake", span_x_mm=96, pickup_y_mm=5.1)
        for prefix, expected in [("Picking up tip", 6), ("Blowing out", 18),
                                 ("Setting Heater-Shaker to Shake at 200 RPM", 2),
                                 ("Deactivating Shaker", 2),
                                 ("Pausing robot operation: Before collecting", 3)]:
            self.assertEqual(sum(c.startswith(prefix) for c in commands), expected)
        collections = [c.split(" of ")[0] for c in commands if c.startswith("Dispensing 150.0")]
        self.assertEqual(collections, [f"Dispensing 150.0 uL into {well}"
                                       for well in ("A2", "A1", "A3", "A1", "A4")])
