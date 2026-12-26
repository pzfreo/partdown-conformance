# Historical mixed-build notes before the frozen sweep

These results are retained for comparison only.

All 43 [sections](../sections.md), 30 [projections](../projections.md),
28 [displays](../../pilots/displays/README.md) and
30 [assembly cases](../../pilots/assemblies/README.md) passed.

These are source counts. The 20,571 files include separate operands, Boolean
orders, changed placements and intermediate programs. A supplied program can
still fail, be declined by PartUp, or need unavailable measurements.
All 163 [STEP import retests](../partup-025.md) passed on PartUp 0.2.5,
including 33 NIST files. The NIST checks cover import and solid validity.
Another 16 [STEP fixtures](../pilot129/README.md) passed, including
two permitted refusals.

[Reviewed outcomes](../README.md) follow the [case review rules](../../AGENTS.md#case-outcomes).
Of the [5,217 assessed cases](../cases.csv), 3,803 passed review (72.90%), 33 have PartUp issues
([nine contact exports](../../pilots/cylinders/contact/README.md) and [24 lofts](../../evidence/discovery/loft/README.md)),
and 1,381 have [insufficient evidence](../../evidence/discovery/syntax-audit/README.md).
The [eight crowned bars](../../pilots/main1ce7/README.md) now pass on 1ce74656, including two formerly affected by PartUp #135.
[Point-contact polygons](../../pilots/v027/point-contact/README.md) account for 16 new passes on 0.2.7.
[Translated extrusion patterns](../../pilots/v027/translated/README.md) add six box unions on the same build.
[Translated cylinders](../../pilots/v027/tube-repeat/README.md) complete all 15 ring unions.
The [PartUp 0.2.6 retest](../../pilots/main16b8/confirm/README.md) reproduced all 35 compiler issue verdicts. It covers only those cases.
The [symmetric parabola retests](../../pilots/parabolic/README.md) account for 21 passes.
The [post-release retest](../main30aa.md) passed 87 of 94 prior issue IDs.
The [next build](../main2e65.md) passed five more. Preserving
[shared arc centres](../../pilots/center/README.md) resolved the remaining
two from that selection.
The [last 13 measurement retests](../../pilots/residual/README.md) passed, leaving no pending reader investigations.
[Family counts](../families.csv)
combine the latest evidence per ID across 0.2.4, 0.2.5, 0.2.7 and builds 30aa4c30, 2e65acf4 and 16b827ee. The [0.2.5 verification](../partup-025.md)
covers 245 previous compiler issues. Rounds 34–135 add 2,672 new cases
on that release. [Placement retests](../pilot118/README.md) added 40 passes.
[Standalone rigid motions](../pilot86/README.md#standalone-rigid-motions) added 27 more.
All 30 [oblique splits](../pilot70/README.md#split-in-plane-coordinates) passed with native split commands in plane coordinates.
The [two heat-set inserts](../pilot133/README.md#opposite-knurl-winds) passed with opposite-handed axial sweeps.
The [32 mirror joins](../pilot86/README.md) passed using Springcraft’s reflected operands.
The 24 [lofts with creased joins](../pilot44/README.md#normal-enabled-retest) were
detected by the normal-enabled judge on retest.
