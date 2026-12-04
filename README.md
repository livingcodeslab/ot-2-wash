# OT-2 water wash for a BioLite 24-well plate

Use a right-mounted P300 Single-Channel GEN2 with 200 µL filter tips to rinse a well, rehearse a room-temperature wash with shaking, or repeat the A5 droplet check. The protocol runs on the OT-2 using Opentrons Python API 2.19. The lab's separate [heater-shaker controller](https://github.com/livingcodeslab/ot-2-shake) handles standalone USB module operation.

## December 4 dummy-chip runs

| Runnable protocol | Tested arrangement |
|---|---|
| [Room-temperature water wash](rehearsals/2026-12-04/water_wash.py) · [Run parameters](rehearsals/2026-12-04/water_wash_parameters.json) | Seven tips A3–G3. Bay 3 water to bay 10 A1, 350 µL total. Three 150 µL collections into plate A2–A4, with two 30-second shakes at 200 rpm and a visual pause after each shake. Use the linked parameter values when importing. |
| [Heated-source refill](rehearsals/2026-12-04/heated_source_refill.py) | H3 tip. Bay 9 A1 held 1 mL PBS. Two cool tube-clearance checks, then a 95 °C block setpoint and one 150 µL transfer to the center of bay 10 A1. Bay 10 heater off. |
| [Room-temperature tube-rack refill](rehearsals/2026-12-04/tube_rack_refill.py) | B4 tip. Visually check nozzle alignment over B4 and tip attachment over the rack, then inspect the approach and pickup depth in bay 5 A1. Transfer 150 µL of the 1 mL PBS fill to bay 10 A1. Both heaters off. |

Each file runs independently. Tip positions are fixed for the recorded runs. The water and heated-source runs used an external +8 mm Y rack offset. A subsequent A4 pickup missed with that offset. B4 succeeded at nominal coordinates after visual alignment. Check the actual rack position and use a fresh tip before each repeat. A successful pickup command alone cannot establish that the tip is attached. The tube scripts model the Fisherbrand 05-408-129 using the NEST 1.5 mL snap-cap definition. Both pause for a clearance check at 10 mm above the modeled tube floor with a 1 mL PBS fill. The bay 5 check demonstrated aspiration from A1. Delivery into empty fraction tubes in A1–A3 still needs rehearsal. The heated-source script waits for the block setpoint. Measure PBS temperature separately for a temperature-dependent experiment.

The [real-chip procedure](https://github.com/livingcodeslab/dnagsyn/blob/main/protocols/2026-12-02-fluorescence-and-hot-wash-recovery.md) includes the heated dummy rehearsal still required for off-plate fraction collection.

## Heating and cooling checkout

The [standalone temperature protocol](rehearsals/module_temperature_check.py) exercises one module per run without transferring liquid. Select bay 9 to heat, actively cool to a lower setpoint and deactivate. Select bay 10 to heat, deactivate the heater and let the block cool passively. The bay 9 cooling parameter has no effect on bay 10. The default heat target is 37 °C and the bay 9 cooling endpoint is 20 °C. For a 95 °C dummy rehearsal, select that heat target explicitly and use heat-rated labware. These are block endpoints. Measure the liquid independently when its temperature matters. If a run is canceled, check the module state in the Opentrons App and deactivate any remaining target. [Opentrons temperature controls](https://docs.opentrons.com/python-api/modules/temperature-module/)

This standalone checkout has been simulated. The December 4 bay 9 refill above used heating and deactivation only.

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

For the tested BioLite plate and adapter, enter the measured A1–A6 center distance (96 mm), seated rim height (26 mm) and nominal well depth (17.5 mm). Use the verified bay 8 rack offset and check that the full pickup path clears the dummy and wall.

**A1 collection position.** Use X = 0 and Y = +4.1 mm from A1’s **programmed** center, with positive Y toward the back. The tip opening starts 1.2 mm above the nominal floor. These are the defaults for dry checks and both water-fraction modes. The protocol sets 1.2 mm as the minimum height for these draws. At the same spot, fills starting at 0.6–1.0 mm were delayed or appeared incomplete. At 1.0 mm additional water entered quickly when the tip rose to 1.2 mm with the plunger stationary. H2 filled visibly when the draw started at 1.2 mm. Restriction near the floor or sidewall is a plausible explanation. The recovered volume was not weighed. [December 4 bench observations](docs/bench-results.md#a1-dummy-chip-pickup-on-december-4-2026)

1. Select **Dry positions only** with four dry wells and a fresh C1 tip. Check centering, floor clearance and the path around the dummy. Before a liquid run on a changed setup, also check that the front-wall touch-offs clear the dummy and lightly meet the wall with a straight tip.
2. For **Room-temp water fractions**, begin with A1–A4 dry, at least 2.65 mL of water in the far-left bay 3 channel, and seven fresh tips from D1 through B2 in bay 8. Two 175 µL additions bring A1 to 350 µL using the 200 µL filter tips. Each addition uses a fresh tip because the dispense ends with a wall touch. Each collection draws 150 µL at 18.572 µL/s, nominally leaving 200 µL in A1. A 150 µL refill restores the starting pool before HOT-1 and HOT-2.
3. For **Water fractions with shaking**, run the same sequence with a 30-second shake at 200 RPM after each refill preceding HOT-1 and HOT-2. Before each draw, confirm the chip edges are parallel to the deck, the straight tip clears the chip and floor, and the opening is submerged. After the draw the robot pauses in the liquid. Check the fill for air before resuming the lift.

A1–A4 dispenses use a midpoint 2.5 mm toward the front of each programmed center. Three blowouts at 92.86 µL/s and a gentle front-wall touch-off remove residual drops. The December 4 position checks used the seated bay 10 plate. The earlier single-well rinse, final drain and A5 droplet check are separate modes with their own positions.

## A5 droplet check

We added three blowouts and a gentle front-wall tip touch-off to remove the droplet left on a 200 µL filter tip. Three blowouts alone left a visible drop. With the touch-off added, Will saw the drop disappear on H6 and confirmed the repeat on fresh tip A7 after shaking. [December 3 bench record](docs/bench-results.md#a5-droplet-check-on-december-3-2026)

To repeat the water test, select **A5 water tip touch-off** with **Heater-Shaker 10**. Enter the measured plate geometry. The tested setup had a 96 mm A1–A6 span, 26 mm seated rim and 17.5 mm nominal depth. Use a fresh bay 8 A1 tip (B1 with **A1 tip already used**), water in bay 3 A1 and room for 200 µL in plate A5. The program pauses for a visual midpoint check, dispenses at the measured center, performs the blowouts and touch-off, and pauses 10 mm above A5 for droplet inspection. Resume to discard the tip.
