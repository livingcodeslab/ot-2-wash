# OT-2 water wash for a BioLite 24-well plate

Use a right-mounted P300 Single-Channel GEN2 with 200 µL filter tips to rinse a well, rehearse a room-temperature wash with shaking, or repeat the A5 droplet check. The protocol runs on the OT-2 using Opentrons Python API 2.19. The lab's separate [heater-shaker controller](https://github.com/livingcodeslab/ot-2-shake) handles standalone USB module operation.

## Deck setup

| Bay | Item | Setup |
| --- | --- | --- |
| 1 | Fred’s equipment | Reserved. Verify clearance for the board and cables before homing. |
| 3 | NEST 360102 12-lane reservoir | A1 at the far left holds ultrapure water. Load at least 2.4 mL for one dry well. A12 at the far right receives waste and starts empty. |
| 4 | Parked reservoir | The layout assumes a NEST 360102. |
| 6 | Parked Opentrons 20 µL filter tip rack | Check the height of any lid before running. |
| 8 | Opentrons 200 µL filter tip rack | Remove the lid. The rinse begins at A1 (back left), or B1 if A1 was used for the dry check. The final draw uses C1. |
| 9 | Temperature Module GEN2 | Keep idle. |
| 10 | Heater-Shaker with Opentrons 96 Flat Bottom Adapter 991-00065 | Seat the lidless Thermo Scientific BioLite 930186 plate with A1 at back left. Keep heating off. The shaker stops before each transfer. |
| 11 and 12 | Latch clearance and fixed trash | Keep bay 11 clear and the trash opening accessible. |

The simulator models the declared labware and modules. Fred’s equipment, parked items in bays 2, 5 and 7 during a shaker run, and any lids or accessories on the modules need a physical clearance check before robot movement.

## Run a single well

1. Download [the Python protocol](./ot2_biolite_24_water_rinse.py) and import it into the Opentrons App. Use the calibrated P300 and the matching 200 µL tip length calibration.
2. Select **Heater-Shaker 10** and leave **All 24 wells** off. Enter the well depth and the height from the adapter’s bottom mounting face to the seated well rim. Leaving the geometry at zero gives a setup-only preview. Run Labware Position Check for this placement.
3. For a dry well, leave **Final drain only** off. Select **A1 tip already used** if the dry check consumed A1. The program primes with 200 µL of water, adds the 200 µL wash, and draws 200 µL into waste. The nominal remainder is 200 µL.
4. To draw the remaining pool, start a **separate run** with **Final drain only** on. Leave the plate seated, supply a fresh C1 tip, and enter the center depth verified clear on this setup in **Final depth below rim**. Resume the final aspiration only when the straight tip opening is in the water. A center draw can leave water near the rim.

The November 20 A1 checkout used a 26.0 mm seated rim height, an estimated 17.5 mm well depth, a 16.7 mm rinse draw and a separate 17.0 mm final draw below the rim. Recheck the geometry when the plate, adapter or position changes. See the [bench record](docs/bench-results.md) for how these values were obtained.

The rinse also accepts a plate on deck in bay 5. The whole-plate option requires measured A1–A6 and A1–D1 center distances, 24 consecutive fresh tips, and at least 11.6 mL in the source lane. Physical testing covered A1 on the stationary shaker.

## Offline tests

From the repository root in a Python 3.12 virtual environment, run:

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

The simulator checks the setup-only default, single-well rinse, separate final draw, fraction rehearsal and A5 droplet check. The test suite runs without connecting to a robot.

## Room-temperature same-plate practice

Use the **Same-plate practice** selector with the Heater-Shaker in bay 10. A1 holds the secured dummy. A2 collects PRE, A3 collects HOT-1 and A4 collects HOT-2. Both HOT labels are practice destinations at room temperature.

Enter the measured A1–A6 center distance, well depth, seated rim height and a pickup point in A1 (positive X toward the right, positive Y toward the back). Water additions go to A1 center, 2 mm above the rim. On this setup the pickup point is 5.1 mm behind center, 0.8 mm above the floor. Confirm the whole pickup path is clear of both dummy and wall. Use the verified bay 8 rack offset for the same seated rack. Keep the original checkout options off.

1. Select **Dry positions only**. Start with four dry wells and a fresh C1 tip. At each pause, inspect the indicated position from outside the enclosure. The run ends by discarding the tip.
2. For a separately authorized liquid rehearsal with the same geometry, select **Room-temp water fractions**. Begin with dry wells, water in reservoir A1 and six fresh tips from D1 through A2 in rack order. The first fill is 200 µL. Each collection draws 150 µL, and each subsequent refill adds 150 µL. These are commanded volumes. Check the dummy remains covered and the tip opening is submerged before each collection.

For the shaken wash, select **Water fractions with shaking**. The module holds 200 RPM for 30 seconds after each refill preceding HOT-1 and HOT-2. Before every collection (PRE included), wait for Will to confirm that the chip edges run parallel to the front and side deck edges, the pickup point is submerged and the tip path is clear. Water-fraction modes issue three blowout strokes with a plunger reset in air between strokes at a trial flow rate of 30 µL/s at each dispense destination. Inspect for residual drops and splashing in the full dummy-chip wash.


## A5 droplet check

We added three blowouts and a gentle front-wall tip touch-off to remove the droplet left on a 200 µL filter tip. Three blowouts alone left a visible drop. With the touch-off added, Will saw the drop disappear on H6 and confirmed the repeat on fresh tip A7 after shaking. [December 3 bench record](docs/bench-results.md#a5-droplet-check-on-december-3-2026)

To repeat the water test, select **A5 water tip touch-off** with **Heater-Shaker 10**. Enter the measured plate geometry. The tested setup had a 96 mm A1–A6 span, 26 mm seated rim and 17.5 mm nominal depth. Use a fresh bay 8 A1 tip (B1 with **A1 tip already used**), water in bay 3 A1 and room for 200 µL in plate A5. The program pauses for a visual midpoint check, dispenses at the measured center, performs the blowouts and touch-off, and pauses 10 mm above A5 for droplet inspection. Resume to discard the tip.

The front-wall position was measured in **A5 only**. The A1–A4 fraction modes retain their earlier blowout settings. The next full wash is planned for December 4, first with a dummy chip to check the dispensing and wall clearances in the working wells, then with the real chip after the dummy wash is reviewed.
