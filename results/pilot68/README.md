# Positional edge selection

The historical label describes an old translator restriction. Every pilot
and expansion source uses the original Springcraft witness directly with
`edges(near: …)`. Multiple witnesses use a sum of selections in the same
fillet command. No edge numbers or rebuilt profiles are needed.

| Historical obstacle | Pilot family | Pilots | Remaining | Passed at 1e-7 |
|---|---|---:|---:|---:|
| Aligned arms | Post foot on a ball | 3 | 9 | 12 |
| Composite | Inside corner of a notch | 3 | 3 | 6 |
| Nonpolygonal | Lens tip edges alone | 3 | 5 | 8 |

B14 and B15 ran on all three families. Lens tips also exercised B31.
The first, middle and last sorted IDs were selected for each family.
All 18 pilot and 34 expansion programs matched their compiled inputs by
SHA-256. Use PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot68/selection.ids target/repeat-pilot68 --normals --closest
target/release/partdown-corpus run results/round68/selection.ids target/repeat-round68 --normals --closest
~~~

See the [historical ID crosswalk](../../evidence/discovery/syntax-audit/translations.csv).
