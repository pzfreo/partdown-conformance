# Native cylinders at contact

These are the 61 remaining cylinder substitutions in three families at
a4cd2db48. The [nine pilots](record.json) took the first, middle and last
sorted eligible ID per family. Seven passed and two inscribed differences
stopped at export. All nine results repeated in the confirmation runs.

| Family | Eligible | Pass at 1e-7 | Unsupported | Refused |
|---|---:|---:|---:|---:|
| Circle contact | 24 | 24 | 0 | 0 |
| Inscribed | 15 | 9 | 6 | 0 |
| Line contact | 22 | 19 | 0 | 3 |

The original records in pilot5 and round5 passed with the older
compiler and Springcraft cylinder alternative. Both the program and
build changed. These results alone cannot isolate the effect of either.
The [488 inputs](sources.csv) match the CLI calls. The offline tests
check all 74 tube definitions, and volume, area and centroid for all
122 operands from the original primitive parameters and local frames.

## Independent reproductions

Use the [2e65acf4 executable](../../../results/main2e65.md#binary).
Run `partup build contact.part -o contact.step` here in a fresh copy
and repeat with clear, line and gap as the file stems. Only clear and
gap produce STEP. The exact contacts report “cannot export a retraced
planar inner wire at a non-manifold contact”. No reader can measure the
missing export. Keep the original judge marks above.

* [Four tangent walls](https://github.com/pzfreo/partup/issues/113).
  A radius 3 cutter of length 3 lies inside the 6 × 6 × 5 block.
  Four lines have zero area. Subtraction leaves volume 180 − 27π,
  area 192 + 36π and centroid (0, 0, 2.5). With radius 2.5 the
  predicted 180 − 18.75π agrees with Quiddity at 121.09513774519137.
* [Resting cylinder](https://github.com/pzfreo/partup/issues/113#issuecomment-8087244416).
  The 8 × 6 × 2 block touches the radius 1 roller along a line of
  length 6. The union has volume 96 + 6π and area 152 + 14π.
  Raising the roller one unit leaves the volume unchanged. Quiddity
  measures 114.8495559215388 on that control.

Tagged 0.2.5 exported the four-wall diagnostic. On identical bytes
(SHA-256 757e68e54e0b2c3dd05b4e0b68b08cfc70ae3fc57d1d061aea905307a062ff25)
Quiddity reported valid and 95.17699835307558. OCCT 7.8.1 reported
95.176998353075803 and invalid, with BRepCheck_SelfIntersectingWire
on faces 3 through 6. Both volumes agree with the formula. The validity
disagreement is an unscored diagnostic. Build 30aa4c30 also declined
this export.

Affected IDs follow in difference then union order.

- inscribed-f83d846dc27470cf
- inscribed-0b48fac5d6ca2b33
- inscribed-72f0907a7b353ed0
- inscribed-92b9544c984e21bf
- inscribed-bda14a381793ad31
- inscribed-ec6d2ac4c310dede
- line-contact-4272c646e707206f
- line-contact-888f70a7b4807d29
- line-contact-d806e957bbb9c032

## Replay from repository root

Set PARTUP to the pinned executable and use an unused output path.

```sh
cargo build --release --locked
bash pilots/cylinders/run.sh target/replay-contact contact
bash pilots/cylinders/run.sh target/replay-contact pilot5 round5
bash pilots/cylinders/audit.sh target/replay-contact pilot5 round5 | diff - pilots/cylinders/contact/sources.csv
```
