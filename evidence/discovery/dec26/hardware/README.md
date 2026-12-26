# Bike, rider and headset designs

Accessed 26 December 2026 UTC. The [register](files.csv) covers 201
public part paths and 197 distinct Git blobs. Occurrences count paths,
including identical designs in different locations. Neither pinned tree
had a .step or .stp file. These observations concern syntax only.

## Partdown 2

[mikebarkmin/rheinwatt](https://github.com/mikebarkmin/rheinwatt/tree/62d09c9bff75b998d3843e5ee1f7ffa221ddf716/art),
62d09c9bff75b998d3843e5ee1f7ffa221ddf716, 25 December 2026 UTC,
[MIT](https://github.com/mikebarkmin/rheinwatt/blob/62d09c9bff75b998d3843e5ee1f7ffa221ddf716/LICENSE).
All 169 part paths in art have version 2 headers.

* Twelve splines occur after the along argument in the handlebar tape
  files, for example [both grips](https://github.com/mikebarkmin/rheinwatt/blob/62d09c9bff75b998d3843e5ee1f7ffa221ddf716/art/cross_bike/tape.part.txt#L10-L11).
  The remaining six occur within paths for rims and helmets, including
  [this rim](https://github.com/mikebarkmin/rheinwatt/blob/62d09c9bff75b998d3843e5ee1f7ffa221ddf716/art/cross_bike/rim.part.txt#L11).
  No plotted spline or explicit knot or periodicity arguments emerged.
  These calls leave the [five regular ring candidates](../../../../pilots/axis/rings/README.md) open.
* The [cross bike](https://github.com/mikebarkmin/rheinwatt/blob/62d09c9bff75b998d3843e5ee1f7ffa221ddf716/art/cross_bike/chain.part.txt#L11)
  and [road bike](https://github.com/mikebarkmin/rheinwatt/blob/62d09c9bff75b998d3843e5ee1f7ffa221ddf716/art/road_bike/chain.part.txt#L11)
  use two polygon offsets each to form chain outlines. All four calls
  take a polygon. The [149 solid offsets](../../../solid-edit-gaps.md#outward-solid-offset)
  require displacing a three-dimensional boundary.
* The 106 slab calls start with 77 rectangles, 17 polygons, four paths,
  four circles and four ellipses. The [helmet](https://github.com/mikebarkmin/rheinwatt/blob/62d09c9bff75b998d3843e5ee1f7ffa221ddf716/art/riders/helmet.part.txt#L11)
  uses a spline within a slab profile. The [fork](https://github.com/mikebarkmin/rheinwatt/blob/62d09c9bff75b998d3843e5ee1f7ffa221ddf716/art/cross_bike/fork.part.txt#L11)
  uses a rotated rectangular slab. These examples agree with the
  region and thickness form in the [PartUp surface guide](https://github.com/pzfreo/partup/blob/03fad970e810cbe6e509b0e39f32143217980824/docs/guide/partdown-2/reference/surfaces.md)
  (03fad970e810cbe6e509b0e39f32143217980824, 26 December 2026 UTC,
  Apache-2.0). Neither form supplies the [121 slab requests](../slabs/README.md)
  with two knot vectors, height coefficients and an independent floor.

## Partdown 3

[SaieshwarTech/eeg-speech-headband](https://github.com/SaieshwarTech/eeg-speech-headband/tree/3b051702e88e1613014937df90c16f68327d72cc/hardware/cad),
3b051702e88e1613014937df90c16f68327d72cc, 26 December 2026 UTC,
[MIT](https://github.com/SaieshwarTech/eeg-speech-headband/blob/3b051702e88e1613014937df90c16f68327d72cc/LICENSE).
All 32 hardware part paths have version 3 headers. The front and rear
bands use splines within paths at line 23. The [speaker shell](https://github.com/SaieshwarTech/eeg-speech-headband/blob/3b051702e88e1613014937df90c16f68327d72cc/hardware/cad/speaker_body.part#L25)
names the back face to remove. The 37 closed shells need a cavity
without an opening. No new fallback follows.

## Reproduction

The [screen](screen.mjs) checks each blob hash, strips quoted strings
and line comments, and records one-based line numbers. Repeated numbers
count multiple calls. Context columns are same-line lexical hints.
They can miss aliases or different spellings. Blank fields establish
no language prohibition. Run the offline check first. The optional
second command needs GitHub access via gh and curl.

~~~bash
set -eo pipefail
d=evidence/discovery/dec26/hardware
node "$d/check.mjs"
node "$d/screen.mjs" | cmp - "$d/files.csv"
~~~

A separate GitHub code search on 26 December 2026 UTC paired partdown
with each of knots, periodic, bspline, nurbs and offset_faces, using
extension:part and extension:txt separately, excluding pzfreo and
HermiTech-L3C. The first 100 results per query yielded no public
.part or .part.txt candidates. Index coverage is incomplete. A calibration
query for spline within hawthorne-ben/eclipse-lamp also missed the
[known example](../lamp/README.md). These searches only identify leads.
