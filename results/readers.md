# OCCT second opinions on current Quiddity failures and timeouts

Each row uses the [current primary record](cases.csv) and its paired replay. The table excludes superseded comparisons, refusals and unsupported marks. OCCT results remain diagnostic. A different mark or reason alone cannot settle which reader or compiler is responsible.

| Review | Quiddity | OCCT | Difference | IDs |
|---|---|---|---|---:|
| B - No public evidence either way | fail | fail | Clause | 1 |
| B - No public evidence either way | fail | fail | None | 23 |
| PartUp issue | fail | fail | Reason | 1 |
| Under review | fail | fail | Reason | 13 |
| Under review | fail | pass | Mark | 54 |
| Under review | fail | timeout | Mark | 10 |
| Under review | timeout | timeout | Reason | 6 |

Difference lists the first discrepancy in mark, headline reason or check verdicts. See [loft checks](pilot44/README.md#normal-enabled-retest) for the Q11 disagreement. The case links lead to review evidence. Search the linked JSON by ID for the two judge explanations and hashes of recorded exports. The [timeout traces](reader-stages.md) cover missing final measurements in rounds 74 and 85.

| ID | Review | Quiddity | OCCT | Difference | Comparison |
|---|---|---|---|---|---|
| [ball-beside-rod-35dc7ca3082505ce](pilot40/../pilot40/README.md) | Under review | fail | pass | Mark | [Both reasons and hashes](pilot40/comparison.json) |
| [ball-beside-rod-aac6c3c7be12ce8f](round40/../pilot40/README.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round40/comparison.json) |
| [chamfer-analytic-pairs-ring-ring-28972a50a0fcc67f](round128/../pilot130/ring-points.md) | Under review | fail | timeout | Mark | [Both reasons and hashes](round128/comparison.json) |
| [chamfer-spheroid-cap-rim-1414e1e5c71fdae3](pilot90/../pilot90/mass.md) | Under review | fail | pass | Mark | [Both reasons and hashes](pilot90/comparison.json) |
| [chamfer-spheroid-cap-rim-2bd348c868ec114e](round90/../pilot90/mass.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round90/comparison.json) |
| [clear-inside-the-box-d3971312fb012d5d](round40/../chain-points.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round40/comparison.json) |
| [clear-inside-the-box-eadc16d7a17acb02](pilot40/../chain-points.md) | Under review | fail | pass | Mark | [Both reasons and hashes](pilot40/comparison.json) |
| [fillet-analytic-pairs-off-axis-1ccdd89578ac67a8](round74/../pilot74/README.md) | Under review | timeout | timeout | Reason | [Both reasons and hashes](round74/comparison.json) |
| [fillet-analytic-pairs-ring-ring-eb0fd9aacf0a5a73](pilot130/../pilot130/ring-points.md) | Under review | fail | timeout | Mark | [Both reasons and hashes](pilot130/comparison.json) |
| [fillet-corner-radius-equals-round-422480fc7ec5d950](round37/../pilot37/README.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round37/comparison.json) |
| [fillet-corner-radius-equals-round-6988d1d73009ec2c](round37/../pilot37/README.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round37/comparison.json) |
| [fillet-corner-radius-equals-round-a2592faf1b3bca98](pilot37/../pilot37/README.md) | Under review | fail | fail | Reason | [Both reasons and hashes](pilot37/comparison.json) |
| [fillet-corner-radius-equals-round-cd6248faba746ad2](round37/../pilot37/README.md) | Under review | fail | fail | Reason | [Both reasons and hashes](round37/comparison.json) |
| [fillet-down-the-crease-wider-0b5d404494fde704](pilot99/../pilot99/crease.md) | Under review | fail | pass | Mark | [Both reasons and hashes](pilot99/comparison.json) |
| [fillet-down-the-crease-wider-479459c24ee00bac](round99/../pilot99/crease.md) | Under review | fail | fail | Reason | [Both reasons and hashes](round99/comparison.json) |
| [fillet-onto-an-earlier-round-turned-321cdf91dcaa3d74](round34/../chain-points.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round34/comparison.json) |
| [fillet-pipe-tee-junction-ac9a13ee05b00474](round74/../pilot74/README.md) | Under review | timeout | timeout | Reason | [Both reasons and hashes](round74/comparison.json) |
| [fillet-pipe-tee-junction-d54ddf467bfb49d3](round74/../pilot74/README.md) | Under review | timeout | timeout | Reason | [Both reasons and hashes](round74/comparison.json) |
| [fillet-pipe-tee-junction-e69078ebd1845206](round74/../pilot74/README.md) | Under review | timeout | timeout | Reason | [Both reasons and hashes](round74/comparison.json) |
| [fillet-rim-takes-the-whole-end-3c01a965877b59c4](pilot37/../pilot37/README.md) | Under review | fail | fail | Reason | [Both reasons and hashes](pilot37/comparison.json) |
| [fillet-rim-takes-the-whole-end-6d7dd2370451c697](round37/../pilot37/README.md) | Under review | fail | fail | Reason | [Both reasons and hashes](round37/comparison.json) |
| [fillet-rim-takes-the-whole-end-746e5d5e4bbfa4a2](round37/../pilot37/README.md) | Under review | fail | fail | Reason | [Both reasons and hashes](round37/comparison.json) |
| [fillet-rim-takes-the-whole-end-8f278d41c78335d6](pilot37/../pilot37/README.md) | Under review | fail | fail | Reason | [Both reasons and hashes](pilot37/comparison.json) |
| [fillet-rim-takes-the-whole-end-b88486fc29762cee](round37/../pilot37/README.md) | Under review | fail | fail | Reason | [Both reasons and hashes](round37/comparison.json) |
| [fillet-rim-takes-the-whole-end-fa613568de7ee3a1](pilot37/../pilot37/README.md) | Under review | fail | fail | Reason | [Both reasons and hashes](pilot37/comparison.json) |
| [fillet-spheroid-cap-rim-18d455c7feda70ad](pilot90/../pilot90/mass.md) | Under review | fail | pass | Mark | [Both reasons and hashes](pilot90/comparison.json) |
| [fillet-spheroid-cap-rim-85f16b9494c6ce87](round90/../pilot90/mass.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round90/comparison.json) |
| [fillet-spheroid-cap-rim-93d82ce2bac75c52](round90/../pilot90/mass.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round90/comparison.json) |
| [fillet-spheroid-cap-rim-f7f68756a67ebd20](pilot90/../pilot90/mass.md) | Under review | fail | pass | Mark | [Both reasons and hashes](pilot90/comparison.json) |
| [horn-tori-2be847034ea1a56e](round81/../pilot81/README.md) | Under review | fail | timeout | Mark | [Both reasons and hashes](round81/comparison.json) |
| [lemons-and-apples-0874ded2127e8faa](round66/../pilot66/README.md) | Under review | fail | timeout | Mark | [Both reasons and hashes](round66/comparison.json) |
| [lemons-and-apples-095fa40569f1ca79](round66/../pilot66/README.md) | Under review | fail | timeout | Mark | [Both reasons and hashes](round66/comparison.json) |
| [lemons-and-apples-3fd3ed33d6682dbd](round66/../pilot66/README.md) | Under review | fail | timeout | Mark | [Both reasons and hashes](round66/comparison.json) |
| [lemons-and-apples-d30e1c829f23e7f1](round66/../pilot66/README.md) | Under review | fail | timeout | Mark | [Both reasons and hashes](round66/comparison.json) |
| [lemons-and-apples-d4123836b4a720c0](round66/../pilot66/README.md) | Under review | fail | timeout | Mark | [Both reasons and hashes](round66/comparison.json) |
| [lemons-and-apples-d71cc1bdf50a7534](round66/../pilot66/README.md) | Under review | fail | timeout | Mark | [Both reasons and hashes](round66/comparison.json) |
| [lemons-and-apples-e8979e4211212350](round66/../pilot66/README.md) | Under review | fail | timeout | Mark | [Both reasons and hashes](round66/comparison.json) |
| [lofts-smooth-004bc7d5e961a7e4](pilot44/joins/lofts-smooth-004bc7d5e961a7e4.json) | B - No public evidence either way | fail | fail | None | [Both reasons and hashes](pilot44/retest/comparison.json) |
| [lofts-smooth-05bf3ae64ac5ee06](round44/joins/lofts-smooth-05bf3ae64ac5ee06.json) | B - No public evidence either way | fail | fail | None | [Both reasons and hashes](round44/retest/comparison.json) |
| [lofts-smooth-0cd65dda721caee2](round44/joins/lofts-smooth-0cd65dda721caee2.json) | B - No public evidence either way | fail | fail | None | [Both reasons and hashes](round44/retest/comparison.json) |
| [lofts-smooth-18048a78a79c2814](round44/joins/lofts-smooth-18048a78a79c2814.json) | B - No public evidence either way | fail | fail | None | [Both reasons and hashes](round44/retest/comparison.json) |
| [lofts-smooth-1c689f736189ec5e](round44/joins/lofts-smooth-1c689f736189ec5e.json) | B - No public evidence either way | fail | fail | None | [Both reasons and hashes](round44/retest/comparison.json) |
| [lofts-smooth-2827c0d93f3ab446](round44/joins/lofts-smooth-2827c0d93f3ab446.json) | B - No public evidence either way | fail | fail | None | [Both reasons and hashes](round44/retest/comparison.json) |
| [lofts-smooth-32da8b5665a861d6](round44/joins/lofts-smooth-32da8b5665a861d6.json) | B - No public evidence either way | fail | fail | None | [Both reasons and hashes](round44/retest/comparison.json) |
| [lofts-smooth-3ce0d6f3f26e4427](round44/joins/lofts-smooth-3ce0d6f3f26e4427.json) | B - No public evidence either way | fail | fail | None | [Both reasons and hashes](round44/retest/comparison.json) |
| [lofts-smooth-4777ee7929a413f9](round44/joins/lofts-smooth-4777ee7929a413f9.json) | B - No public evidence either way | fail | fail | None | [Both reasons and hashes](round44/retest/comparison.json) |
| [lofts-smooth-56e32bdb7b63e60a](round44/joins/lofts-smooth-56e32bdb7b63e60a.json) | B - No public evidence either way | fail | fail | None | [Both reasons and hashes](round44/retest/comparison.json) |
| [lofts-smooth-75488ff7092ca35e](round44/joins/lofts-smooth-75488ff7092ca35e.json) | B - No public evidence either way | fail | fail | None | [Both reasons and hashes](round44/retest/comparison.json) |
| [lofts-smooth-7592ff5c22a72263](round44/joins/lofts-smooth-7592ff5c22a72263.json) | B - No public evidence either way | fail | fail | Clause | [Both reasons and hashes](round44/retest/comparison.json) |
| [lofts-smooth-7d080fa605be67fe](pilot44/joins/lofts-smooth-7d080fa605be67fe.json) | B - No public evidence either way | fail | fail | None | [Both reasons and hashes](pilot44/retest/comparison.json) |
| [lofts-smooth-7d33b71d467006f8](round44/joins/lofts-smooth-7d33b71d467006f8.json) | B - No public evidence either way | fail | fail | None | [Both reasons and hashes](round44/retest/comparison.json) |
| [lofts-smooth-806462139f304c38](round44/joins/lofts-smooth-806462139f304c38.json) | B - No public evidence either way | fail | fail | None | [Both reasons and hashes](round44/retest/comparison.json) |
| [lofts-smooth-8e662a3b4a616d69](round44/joins/lofts-smooth-8e662a3b4a616d69.json) | B - No public evidence either way | fail | fail | None | [Both reasons and hashes](round44/retest/comparison.json) |
| [lofts-smooth-8e760196365ad1bc](round44/joins/lofts-smooth-8e760196365ad1bc.json) | B - No public evidence either way | fail | fail | None | [Both reasons and hashes](round44/retest/comparison.json) |
| [lofts-smooth-a6cefd27a64ed3b0](round44/joins/lofts-smooth-a6cefd27a64ed3b0.json) | B - No public evidence either way | fail | fail | None | [Both reasons and hashes](round44/retest/comparison.json) |
| [lofts-smooth-b77f2367b333f64d](round44/joins/lofts-smooth-b77f2367b333f64d.json) | B - No public evidence either way | fail | fail | None | [Both reasons and hashes](round44/retest/comparison.json) |
| [lofts-smooth-bfb22734171bccca](round44/joins/lofts-smooth-bfb22734171bccca.json) | B - No public evidence either way | fail | fail | None | [Both reasons and hashes](round44/retest/comparison.json) |
| [lofts-smooth-cbeb17545e70f288](round44/joins/lofts-smooth-cbeb17545e70f288.json) | B - No public evidence either way | fail | fail | None | [Both reasons and hashes](round44/retest/comparison.json) |
| [lofts-smooth-d37e21bd2202d601](round44/joins/lofts-smooth-d37e21bd2202d601.json) | B - No public evidence either way | fail | fail | None | [Both reasons and hashes](round44/retest/comparison.json) |
| [lofts-smooth-ee5b680b31559233](round44/joins/lofts-smooth-ee5b680b31559233.json) | B - No public evidence either way | fail | fail | None | [Both reasons and hashes](round44/retest/comparison.json) |
| [lofts-smooth-f6be9e0065ebd187](pilot44/joins/lofts-smooth-f6be9e0065ebd187.json) | B - No public evidence either way | fail | fail | None | [Both reasons and hashes](pilot44/retest/comparison.json) |
| [near-coincident-boxes-606d4cb2c19f1ee5](round2/boxes.md) | Under review | fail | fail | Reason | [Both reasons and hashes](round2/comparison.json) |
| [near-coincident-boxes-e35f8199cf77a812](round2/boxes.md) | Under review | fail | fail | Reason | [Both reasons and hashes](round2/comparison.json) |
| [projections-42b538890cf4f4dd](round116/../projections.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round116/retest/comparison.json) |
| [projections-578aa4368d48c92d](round116/../projections.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round116/retest/comparison.json) |
| [projections-6197805224e36d63](round116/../projections.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round116/retest/comparison.json) |
| [projections-860b94fd7a91290c](round116/../projections.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round116/retest/comparison.json) |
| [projections-93ad2773044e88ce](round116/../projections.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round116/retest/comparison.json) |
| [projections-a6c6e9c5714670d5](round116/../projections.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round116/retest/comparison.json) |
| [projections-b302671a259260c7](round116/../projections.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round116/retest/comparison.json) |
| [projections-b34af6d3cf1c35e4](round116/../projections.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round116/retest/comparison.json) |
| [projections-c062358650649f6f](round116/../projections.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round116/retest/comparison.json) |
| [random-chains-0e59080274b93a96](round8/../chain-points.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round8/comparison.json) |
| [sections-3532cc050979c86e](round116/../sections.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round116/curved/comparison.json) |
| [sections-b1a3297796712c62](round116/../sections.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round116/curved/comparison.json) |
| [sections-fdc8acac903e1b16](round116/../sections.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round116/curved/comparison.json) |
| [sections-ffb87920189c0f02](pilot116/../sections.md) | Under review | fail | pass | Mark | [Both reasons and hashes](pilot116/sections/comparison.json) |
| [sections-in-a-face-33a86ccb7a51d944](pilot120/../sections.md) | Under review | fail | pass | Mark | [Both reasons and hashes](pilot120/sections/comparison.json) |
| [sections-in-a-face-750ab42c0e05aa56](pilot120/../sections.md) | Under review | fail | pass | Mark | [Both reasons and hashes](pilot120/sections/comparison.json) |
| [sections-in-a-face-a80e9f9f6026bab0](pilot120/../sections.md) | Under review | fail | pass | Mark | [Both reasons and hashes](pilot120/sections/comparison.json) |
| [sections-near-a-crest-00ef5b45f0dfbddc](pilot120/../sections.md) | Under review | fail | pass | Mark | [Both reasons and hashes](pilot120/curved/comparison.json) |
| [sections-near-a-crest-d72e59a0d3f41afe](pilot120/../sections.md) | Under review | fail | pass | Mark | [Both reasons and hashes](pilot120/curved/comparison.json) |
| [sections-near-a-crest-e44a394ef1f69530](pilot120/../sections.md) | Under review | fail | pass | Mark | [Both reasons and hashes](pilot120/curved/comparison.json) |
| [sections-through-a-cylinders-axis-49b119fb286fee76](pilot120/../sections.md) | Under review | fail | pass | Mark | [Both reasons and hashes](pilot120/sections/comparison.json) |
| [sections-through-a-cylinders-axis-c3db41fb4403af02](pilot120/../sections.md) | Under review | fail | pass | Mark | [Both reasons and hashes](pilot120/sections/comparison.json) |
| [sections-through-a-cylinders-axis-f0ecc24dce60369a](pilot120/../sections.md) | Under review | fail | pass | Mark | [Both reasons and hashes](pilot120/sections/comparison.json) |
| [spheroids-114a4a0af73bbe38](pilot90/../pilot90/mass.md) | Under review | fail | pass | Mark | [Both reasons and hashes](pilot90/comparison.json) |
| [spheroids-2046dd0e32e52398](round90/../pilot90/mass.md) | Under review | fail | fail | Reason | [Both reasons and hashes](round90/comparison.json) |
| [spheroids-20c82866f4b965c6](round90/../pilot90/mass.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round90/comparison.json) |
| [spheroids-4830992dd20b2515](round90/../pilot90/mass.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round90/comparison.json) |
| [spheroids-5a968cd4b12e9baf](round90/../pilot90/mass.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round90/comparison.json) |
| [spheroids-5f0e40801915886f](round90/../pilot90/mass.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round90/comparison.json) |
| [spheroids-723265c918c3d1ef](round90/../pilot90/mass.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round90/comparison.json) |
| [spheroids-7f3ba94be87361ea](round90/../pilot90/mass.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round90/comparison.json) |
| [spheroids-85628b412fc588c3](round90/../pilot90/mass.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round90/comparison.json) |
| [spheroids-891a77f58e391810](pilot90/../pilot90/mass.md) | Under review | fail | pass | Mark | [Both reasons and hashes](pilot90/comparison.json) |
| [spheroids-92099c67a7ecd567](round90/../pilot90/mass.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round90/comparison.json) |
| [spheroids-9c9d7aa34680c7b6](round90/../pilot90/mass.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round90/comparison.json) |
| [spheroids-a02fa00c033cfef6](round90/../pilot90/mass.md) | Under review | fail | fail | Reason | [Both reasons and hashes](round90/comparison.json) |
| [spheroids-bd46f6929f7eb475](round90/../pilot90/mass.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round90/comparison.json) |
| [spheroids-c4edf3cdc7ea7b5d](round90/../pilot90/mass.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round90/comparison.json) |
| [spheroids-d49c9042c77e550b](round90/../pilot90/mass.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round90/comparison.json) |
| [spheroids-e9202b3a252471eb](round90/../pilot90/mass.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round90/comparison.json) |
| [spheroids-f5fd4aea28711c41](round90/../pilot90/mass.md) | Under review | fail | pass | Mark | [Both reasons and hashes](round90/comparison.json) |
| [sweeps-twisted-45d01cd83ce270d5](round85/../pilot85/README.md) | Under review | timeout | timeout | Reason | [Both reasons and hashes](round85/comparison.json) |
| [sweeps-twisted-b9dd1be5123dbfad](round85/../pilot85/README.md) | Under review | timeout | timeout | Reason | [Both reasons and hashes](round85/comparison.json) |
| [tangent-to-axis-f8e291e1f4a22a21](pilot71/README.md) | Under review | fail | pass | Mark | [Both reasons and hashes](pilot71/comparison.json) |
| [void-touching-skin-71580825a19fb56d](round82/../pilot82/README.md) | PartUp issue | fail | fail | Reason | [Both reasons and hashes](round82/comparison.json) |
