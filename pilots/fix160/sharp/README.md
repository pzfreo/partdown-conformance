# Sharp tips between two spline walls

26 December 2026 UTC. Original Partdown 2 diagnostics on the
[57c7ebded binary](../README.md#reproduction), Quiddity 0.7.3 and
OCCT 7.8.1. The [Springcraft generator](../../../upstream/suite/src/generate/splines.rs#L1406-L1496)
specifies how the two simultaneously named edges meet. Each run meets
the other along a crease. We did not replace this with successive edits.

## Eight archived declines

[Contact audit](contacts.mjs) on the unchanged [expansion report](../remaining.json.gz).
The supplied profiles are intersected to form a lens. The two walls turn
by 59.40852° at each tip. The audit solves for the intersection of their
normal offsets. It uses unit-knot span parameters starting at zero.

* Four pocket fillets need both offsets to extend beyond the tip.
  At the top, parameter 7.944354 becomes 7.871897 to 7.892822 and
  1.539986 becomes 1.603554 to 1.630906 over the supplied radii.
  Neither contact crosses a knot. [PartUp #171](https://github.com/pzfreo/partup/issues/171)
  isolates the refusal to trim the two rounds together.
* Four boss chamfers use an inward offset of 1 mm at the top.
  At each tip the first parameter moves from 7.944354 to 8.004390,
  crossing knot 8. The other moves from 1.539986 to 1.472080.
  [PartUp #173](https://github.com/pzfreo/partup/issues/173) isolates a
  chamfer that must continue onto the next span to meet the other run.

These links are candidate diagnoses for the two groups. The original
judge marks stay unsupported. No passing cases were rerun.

## Original controls

The first nine programs compare circular walls, parabolic walls and the
same parabolic walls made by intersecting two prisms. All bosses stand
4 mm high and pockets are 4 mm deep. The 20 × 16 × 8 mm plate has top
at z = 0. All dimensions and the common 1 mm finish are in the programs.

| Operation | Circular | Parabolic | Intersected parabolas | Additional short cubic tips |
|---|---|---|---|---|
| Pocket fillet | [Built](pocket-round.part) | [Declined](pocket-direct.part) | [Declined](pocket-intersect.part) | [Declined](pocket-new.part) |
| Boss fillet | [Built](boss-round.part) | [Built](boss-direct.part) | [Built](boss-intersect.part) | [Built](boss-new.part) |
| Boss chamfer | [Built](bevel-round.part) | [Built](bevel-direct.part) | [Built](bevel-intersect.part) | [Declined](bevel-new.part) |

The direct and intersected forms use the [symmetric three-point rule](../../parabolic/README.md).
The upper wall is f(x) = 2.5 − x²/10, with its reflection below. The
last column adds 0.0015625 − 0.1 max(0, |x|−4.75)³ to f. The join is
C² and the third derivative changes. [Station checks](stations.mjs)
verify that each span obeys the [four-point rule](../../../evidence/discovery/dec26/knob/README.md).

For an outward offset d set s = √(1+f′²), X = x − d f′/s, Y = f + d/s.
The section area A(d) equals 4 times the integral of Y X′ from 0
to the positive root of Y. Here X′ = 1 − d f″/s³ stays positive.
The circular controls use the intersection of two disks of radius
6.25+d with centres 7.5 apart. In each case the offset curves meet at
the two tips. For a fillet take d = ±(1−cos θ) over a rise sin θ,
positive for the pocket and negative for the boss. For the chamfer
take d equal to the negative rise. Integrate section area over the
rise and add 3 A(0) for the straight portion before adding to or
subtracting from the plate volume.

[Quadrature](check.mjs) compares 256 and 512 intervals per integral.
All eight successful control volumes [measured by Quiddity](measurements.csv)
agree within 1e-8 mm³. This diagnostic bound has no effect on scoring.

## Separate STEP domain failure

Splitting the parabola without changing its third derivative exposed
a problem before the finish. [PartUp #172](https://github.com/pzfreo/partup/issues/172)
uses a [single arch](one.part) to isolate the union. Its area above the
chord is 50/3 mm². The expected volume is 2560 + 4 × 50/3 mm³.

On [identical STEP bytes](one.step), Quiddity gives 2597.8875816993464
and OCCT gives 2626.6666666666674 mm³. OCCT classifies (0,1,2) as
on the boundary even though it is inside. [The domain check](domain.mjs)
traces face #481 to a Z extrusion whose clamped spline has x controls
between 3 and 5. Its edge #476 reaches (−5,0,4) with a pcurve at
u = 13.8558033277, five times the last knot. Polynomial extrapolation
can recover the intended surface outside the exported spline domain.
The disagreement alone does not identify a reader fault.

## Reproduce

Run offline from the repository root. The controls require the pinned
PARTUP and an empty OUT directory. Four builds are expected to decline.

~~~bash
d=pilots/fix160/sharp
for audit in contacts stations check domain; do node "$d/$audit.mjs"; done
for p in "$d"/*.part; do
  step="$OUT/$(basename "$p").step"
  if "$PARTUP" build "$p" -o "$step"; then
    target/release/examples/inspect_export "$step"
  fi
done
printf '%s\n' "$d/one.step" mass "$d/one.step" 'classify 1e-7 1 0 1 2' | target/release/occt-measure
~~~
