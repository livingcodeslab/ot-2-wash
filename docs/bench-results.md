# Water checkout bench results

## A1 rinse on November 20, 2026

The OT-2 completed the A1 rinse in 32 commands with zero reported errors. Water was visible in A1 after filling and in the waste lane after draining. The operator observed no spill. Volumes below are pipette commands. Recovery was assessed visually.

| Operation | Tip in bay 2 | Source → destination | Commanded volume |
| --- | --- | --- | --- |
| Prime | B1 | Bay 4 A1 → plate A1 | 200 µL |
| Wash | Same B1 | Bay 4 A1 → plate A1 | 200 µL |
| Rinse draw | Same B1 | Plate A1 → bay 3 A12 | 200 µL |
| Separate final draw | Fresh C1 | Center of plate A1 → bay 3 A12 | 200 µL aspiration setting |

### Setting the November 20 working height

The seated rim was 26.0 mm above the mounting reference. During the dry check the tip was visibly clear at 17.0 mm below the rim and bent at 18.0 mm. The robot lifted the tip, and the operator confirmed the plate stayed flat. The 17.5 mm midpoint served as the nominal well depth. The rinse tip worked at 16.7 mm below the rim.

For the follow-up draw, the operator confirmed the fresh C1 tip was straight and in the water at 17.0 mm below the rim. The robot aspirated at 12 µL/s, dispensed to A12 at 45 µL/s, discarded the tip and parked. A small amount remained near the rim and was left in place. The actual recovered volume was not measured.

### November 20 code provenance

The [bench-tagged rinse file](https://github.com/livingcodeslab/ot-2-wash/blob/a1-rinse-bench-2026-11-20/ot2_biolite_24_water_rinse.py) has SHA-256 `068a76bc2f43d47ce71bf42730d1c4d4034b6990ce2e0c57e56c50ca576954ae`. The follow-up draw ran through supervised robot commands. The current importable protocol packages that sequence as an optional mode and has been tested in the offline simulator. The November 20 checkout covered A1 at 0 RPM.

## A5 droplet check on December 3, 2026

The right P300 GEN2 dispensed 200 µL of water into plate A5 on the bay 10 Heater-Shaker. Three blowouts at 92.86 µL/s alone left a visible droplet. We added a gentle tip touch-off at the front inner wall after the blowouts.

| Step | Tested setting |
| --- | --- |
| Draw and dispense | Draw 200 µL from the far-left channel of the bay 3 reservoir at 27.858 µL/s. Dispense at 23.215 µL/s, 2 mm above the A5 rim at the measured midpoint. |
| Blow out | Three strokes at 92.86 µL/s at the dispense position, resetting the plunger in air between strokes. |
| Tip touch-off | Lower at the midpoint to 1 mm below the rim. Approach the front wall at 1 mm/s to a tip-center position 0.30 mm inside the sighted edge. Hold for 0.5 s, return to the midpoint at 1 mm/s, then lift to 10 mm above the rim for inspection. |

**A5 position.** With rearward positive, the sighted front and back edges were −9.875 and +5.775 mm from the programmed center. The midpoint was −2.050 mm. The touch-off target was −9.575 mm. These coordinates apply to this seated plate in bay 10.

**Observed result.** Will saw no droplet on H6 after the touch-off. Following 30 seconds at 200 RPM, the shaker returned to 0 RPM, and the front and back gaps still looked equal. Will saw H6 lightly touch the wall and stay straight. A fresh A7 tip repeated the 200 µL transfer, three blowouts and touch-off. Will reported that the repeat worked. The operator checked for a visible drop. Delivered volume was not measured.

**Plan recorded December 3.** The lab planned a dummy-chip wash with clearance checks in A1–A4 before using a real chip.

## A1 dummy-chip pickup on December 4, 2026

Use **X = 0, Y = +4.1 mm from A1’s programmed center and Z = 1.2 mm above the nominal floor** for A1 dummy-chip water collection on the bay 10 Heater-Shaker. Positive Y points toward the back of the OT-2. This location is 1 mm closer to the center than the earlier pickup path. For each trial below, Will reset A1 to 350 µL of water and confirmed the chip was parallel to the deck and the pickup point covered. The right P300 GEN2 was commanded to draw 150 µL at 18.572 µL/s with a fresh 200 µL filter tip.

| Bay 8 tip | Y offset | Starting height above floor | Operator observation |
| --- | ---: | ---: | --- |
| D2 | +5.1 mm | 0.6 mm | No water was visible in the submerged tip. Raising it to 0.8 mm with the plunger still produced no visible rise. Water entered during the subsequent retraction. |
| E2 | +4.1 mm | 0.6 mm | No water was visible at 0.6 mm or after the lift to 0.7 mm. Water entered with no visible air when the tip rose to 0.9 mm with the plunger still. |
| F2 | +4.1 mm | 0.9 mm | Will saw water enter slowly and estimated the fill took about 20 seconds. |
| G2 | +4.1 mm | 1.0 mm | The fill appeared incomplete during the submerged pause. Additional water entered quickly when the tip rose to 1.2 mm with the plunger still. |
| H2 | +4.1 mm | 1.2 mm | The draw started at 1.2 mm. The robot held the tip at that height after the 8.89-second aspiration command, and Will reported a successful fill before lifting. |

**Why 1.2 mm is the operating minimum here.** The lower starting heights gave delayed or apparently incomplete fills. Water entering as the tip rose with the plunger stationary is consistent with a restricted tip opening near the floor or sidewall. A rounded transition between the floor and wall could explain this behavior. The lab did not measure the local curvature or establish physical contact. The minimum applies to this seated plate, dummy chip and pickup location. The H2 result was a visual check on water uptake. The lab did not independently measure the recovered volume.
