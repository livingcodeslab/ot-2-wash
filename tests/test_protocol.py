"""Run the importable protocol with the Opentrons offline simulator."""
import ast
import io
from pathlib import Path
import unittest

from opentrons.protocols.execution.errors import ExceptionInProtocolError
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
        steps = simulate_commands(**BENCH, practice="water_shake", span_x_mm=96)
        commands = [c["text"] for c in steps]
        self.assertEqual([s for s in commands if s.startswith("Picking up tip")],
                         [f"Picking up tip from {tip} of {TIPS}"
                          for tip in ("D1", "E1", "F1", "G1", "H1", "A2", "B2")])
        for prefix, expected in [("Setting Heater-Shaker to Shake at 200 RPM", 2),
                                 ("Deactivating Shaker", 2), ("Blowing out", 21),
                                 ("Pausing robot operation: Before collecting", 3)]:
            self.assertEqual(sum(c.startswith(prefix) for c in commands), expected)
        expected = []
        for index, well in enumerate(("A2", "A3", "A4")):
            for volume in ((175, 175) if index == 0 else (150,)):
                expected.extend([f"Aspirating {volume}.0 uL from {WATER}",
                                 f"Dispensing {volume}.0 uL into {PLATE_A1}"])
            destination = PLATE_A1.replace("A1 of", f"{well} of")
            expected.extend([f"Aspirating 150.0 uL from {PLATE_A1}",
                             f"Dispensing 150.0 uL into {destination}"])
        self.check_liquids(commands, expected)
        for i, line in enumerate(commands):
            if not line.startswith("Dispensing"):
                continue
            position = steps[i]["location"]
            rim = position.labware.as_well().top().point
            self.assertAlmostEqual(position.point.y - rim.y, -2.5)
            self.assertAlmostEqual(position.point.z - rim.z, 2)
            drop = next(j for j in range(i + 1, len(steps)) if commands[j].startswith("Dropping"))
            dispensed = steps[i + 1:drop]
            blows = [c for c in dispensed if c["text"].startswith("Blowing out")]
            self.assertEqual(len(blows), 3)
            self.assertTrue(all(c["instrument"].flow_rate.blow_out == 92.86 for c in blows))
            moves = [c["location"].point for c in dispensed if c["text"].startswith("Moving")]
            self.assertIn((0.0, -10.275, -1.0), [(round(point.x - rim.x, 3),
                                                  round(point.y - rim.y, 3),
                                                  round(point.z - rim.z, 3)) for point in moves])

    def test_fraction_draws_at_validated_location(self):
        for mode in ("water", "water_shake"):
            with self.subTest(mode=mode):
                steps = simulate_commands(**BENCH, practice=mode, span_x_mm=96)
                draws = [i for i, step in enumerate(steps)
                         if step["text"].startswith("Aspirating 150.0 uL from " + PLATE_A1)]
                self.assertEqual(len(draws), 3)
                for i, label in zip(draws, ("PRE", "HOT-1", "HOT-2")):
                    self.assertIn("Before withdrawing " + label, steps[i - 1]["userMessage"])
                    self.assertIn("parallel to the deck", steps[i - 1]["userMessage"])
                    position = steps[i]["location"]
                    floor = position.labware.as_well().bottom().point
                    self.assertEqual(steps[i - 2]["location"].point, position.point)
                    self.assertAlmostEqual(steps[i - 3]["location"].point.z - floor.z, 2.0)
                    self.assertAlmostEqual(position.point.x - floor.x, 0.0)
                    self.assertAlmostEqual(position.point.y - floor.y, 4.1)
                    self.assertAlmostEqual(position.point.z - floor.z, 1.2)
                    self.assertTrue(steps[i]["text"].endswith(" at 18.572 uL/sec"))
                    self.assertIn("userMessage", steps[i + 1], "Pause to inspect before lifting")
                    self.assertGreater(steps[i + 2]["location"].point.z, position.point.z)

    def test_fraction_draw_height_lower_limit(self):
        with self.assertRaisesRegex(ExceptionInProtocolError, "between 1.2 and"):
            simulate_commands(**BENCH, practice="water", span_x_mm=96, pickup_height_mm=1.1)

    def test_dry_check_uses_selected_draw_height(self):
        for settings, height in (({}, 1.2), ({"pickup_height_mm": 1.5}, 1.5)):
            with self.subTest(height=height):
                steps = simulate_commands(**BENCH, practice="dry", span_x_mm=96, **settings)
                a1 = [c["location"] for c in steps if c["text"].startswith("Moving to " + PLATE_A1)]
                draws = [pos.point - pos.labware.as_well().bottom().point for pos in a1]
                self.assertIn((0.0, 4.1, height), [(round(p.x, 3), round(p.y, 3), round(p.z, 3))
                                                  for p in draws])
                self.check_liquids([s["text"] for s in steps], [])
