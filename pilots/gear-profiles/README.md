# Can gear reproduce Springcraft tooth profiles?

26 December 2026 UTC. **Keep eight IDs in B.** The documented Partdown 2
gear command builds all nine section controls on [PartUp 0.2.6 main
16b827ee](../main16b8/README.md#reproduce). Its exported tooth flanks
are straight segments between the circular root and tip arcs. Springcraft
specifies curved rational quadratic segments with individual controls and
weights. The two outlines differ even before adding a bore, joining a hub
or twisting the section.

The [Partdown 2 gear reference](https://github.com/pzfreo/partup/blob/16b827ee1a7bc162c9f6db216d6eee8de505e744/docs/guide/partdown-2/reference/profiles.md#gear-outlines)
(Apache-2.0, accessed 26 December 2026 UTC) establishes tooth count,
module, pressure angle, backlash and rotation. It does not specify
Springcraft's flank subdivision or root blends. The compiler observations
below establish no language prohibition or compiler defect. The
[separate Partdown 3 observations](../../evidence/discovery/hoses/gears.md)
concern vertices and leave the curves joining those vertices unresolved.

## Scope and results

The [input table](inputs.tsv) lists name, teeth, module in mm and
backlash in mm. Each independent control extrudes the nominal gear by
1 mm. The [measurements](measured.csv) give IDs, file hashes, edge
counts, radii and unrounded areas. These are diagnostic controls only.
They neither replace the supplied profile nor receive a Springcraft mark.

| Control | Teeth | Requested mm² | Exported mm² | Difference mm² |
|---|---:|---:|---:|---:|
| Spur pinion | 18 | 558.9444 | 556.5009 | −2.4434 |
| Spur wheel | 40 | 2802.8785 | 2802.4417 | −0.4368 |
| Lightened spur | 60 | 2813.0596 | 2812.9529 | −0.1067 |
| Left helix section | 20 | 1230.7499 | 1225.8790 | −4.8709 |
| Right helix section | 24 | 1001.8366 | 998.5003 | −3.3364 |
| Ring space compared with an external outline | 48 | 1815.8465 | 1797.1903 | −18.6562 |
| Meshing pinion | 18 | 551.7556 | 549.3122 | −2.4434 |
| Meshing wheel | 40 | 2786.7797 | 2786.3429 | −0.4368 |
| Equal meshing pair | 20 | 1221.8624 | 1216.9915 | −4.8709 |

[Springcraft's single gears](../../upstream/suite/src/generate.rs#L3122-L3152)
contribute six profiles. For the [meshing pairs](../../upstream/suite/src/generate.rs#L3451-L3457)
use both sizes of the unequal pair and one of the equal pair. The
[generator](../../upstream/suite/src/generate/parts.rs#L1013-L1033)
multiplies backlash by module. The two equal gears differ by a rigid
placement, which preserves area. The checker verifies both requested
areas. Helical cases compare only the transverse section. The ring
control tests only the proposed use of an external gear to describe the
space. Its 22.75 and 25 mm radii already differ from the [required
23 and 25.25 mm](../../upstream/suite/src/generate/parts.rs#L744-L766).

For the other eight controls the radii agree. The exported lower wires
have two circular arcs and 24 or 26 line segments per tooth. A rotation
cannot change enclosed area. For the 18, 40 and 20 tooth pairs, the
area discrepancy changes by less than 3e-11 mm² between zero and the
requested nonzero backlash. The comparison supplies no basis for
altering backlash or any other input to compensate.

## Independent checks

The [read-only diagnostic](../../examples/gear_sections.rs) reads the
original recorded segments. Their [definition](../../upstream/suite/src/generate/parts.rs#L451-L648)
requires the individual conics even though they approximate an involute.
For a closed loop use half the integral of x dy − y dx. Each segment
from A to B contributes the signed chord triangle det(A,B)/2 plus a
correction. For a circular arc it is r²(θ−sin θ)/2. For control P and
weights 1,w,1 write D=1−2(1−w)t(1−t). Substituting the rational quadratic
gives the following correction with h=√(1−w²).

    det(P−A,B−A) ∫₀¹ w t² / D² dt
      = det(P−A,B−A) w (acos(w)−w h) / (2 h³)

All recorded weights lie strictly between zero and one. The signed
sum agrees in magnitude with Springcraft's own profile integration
within 1e-9 mm². The calculation uses the inner wire alone for the ring.

Quiddity reads the PartUp exports and checks a single valid solid.
For each bottom edge use the oriented triangle area for a line and
the oriented sector area for a concentric arc, checking arc sense
and sweep. The area sum agrees with solid volume divided by the
1 mm depth within 1e-8 mm². These numerical checks do not modify
Springcraft tolerances. [OCCT measurements](occt.csv) are a secondary
check on the same STEP hashes. Both readers accepted all nine solids.
The largest difference between the two derived areas was below
8.2e-12 mm².

## Reproduce

Set PARTUP to the pinned CLI. Build the optional OCCT helper using
the repository instructions. Run from the repository root.

~~~bash
set -euo pipefail
d=pilots/gear-profiles
w=$(mktemp -d)
bash "$d/run.sh" "$w/step"
cargo run --locked --release --example gear_sections -- "$w/step" > "$w/measured.csv"
cmp "$w/measured.csv" "$d/measured.csv"
bash "$d/occt.sh" "$w/step" "$w/measured.csv" > "$w/occt.csv"
cmp "$w/occt.csv" "$d/occt.csv"
~~~

For an offline check of the nine archived comparisons, run
`cargo test --locked --release --example gear_sections`. This checks
the original section integrals, source hashes and agreement of both
readers against each recorded STEP hash without a compiler invocation.
