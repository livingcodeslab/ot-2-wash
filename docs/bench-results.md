# Water checkout on November 20, 2026

The OT-2 completed the A1 rinse in 32 commands with zero reported errors. Water was visible in A1 after filling and in the waste lane after draining. The operator observed no spill. Volumes below are pipette commands. Recovery was assessed visually.

| Operation | Tip in bay 2 | Source → destination | Commanded volume |
| --- | --- | --- | --- |
| Prime | B1 | Bay 4 A1 → plate A1 | 200 µL |
| Wash | Same B1 | Bay 4 A1 → plate A1 | 200 µL |
| Rinse draw | Same B1 | Plate A1 → bay 3 A12 | 200 µL |
| Separate final draw | Fresh C1 | Center of plate A1 → bay 3 A12 | 200 µL aspiration setting |

## Setting the working height

The seated rim was 26.0 mm above the mounting reference. During the dry check the tip was visibly clear at 17.0 mm below the rim and bent at 18.0 mm. The robot lifted the tip, and the operator confirmed the plate stayed flat. The 17.5 mm midpoint served as the nominal well depth. The rinse tip worked at 16.7 mm below the rim.

For the follow-up draw, the operator confirmed the fresh C1 tip was straight and in the water at 17.0 mm below the rim. The robot aspirated at 12 µL/s, dispensed to A12 at 45 µL/s, discarded the tip and parked. A small amount remained near the rim and was left in place. The actual recovered volume was not measured.

## Code provenance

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

**Next run.** On December 4, rehearse the full wash on a dummy chip, including clearance checks in A1–A4. Review the dummy-chip result before running the real chip.
