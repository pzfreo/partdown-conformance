# Partdown 3 open splines with nine and thirteen stations

## Published evidence

Youngermaster, *Corner Stack Shelf*, revision
[e35f5d90283c694697373505198f133327ba335d](https://github.com/Youngermaster/corner-stack-shelf/tree/e35f5d90283c694697373505198f133327ba335d),
committed and accessed 2026-12-26 UTC. The [author](https://github.com/Youngermaster/corner-stack-shelf/blob/e35f5d90283c694697373505198f133327ba335d/README.md#licence)
specifies [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Each source uses the current path point as the first interpolation station.
The two diagnostic ribs adapt the wing coordinates to the XY plane, close
to the axis and extrude just 2 mm. All other features are omitted.

| Source | Published STEP | Matching curves | Height | Stations |
|---|---|---|---:|---:|
| [Short](https://github.com/Youngermaster/corner-stack-shelf/blob/e35f5d90283c694697373505198f133327ba335d/cad/leg_short.part.txt#L14-L16) | [Short STEP](https://github.com/Youngermaster/corner-stack-shelf/blob/e35f5d90283c694697373505198f133327ba335d/step/leg_short.step) | 554 and 569 | 120 | 9 |
| [Tall](https://github.com/Youngermaster/corner-stack-shelf/blob/e35f5d90283c694697373505198f133327ba335d/cad/leg_tall.part.txt#L14-L16) | [Tall STEP](https://github.com/Youngermaster/corner-stack-shelf/blob/e35f5d90283c694697373505198f133327ba335d/step/leg_tall.step) | 602 and 617 | 220 | 13 |

Both orthogonal wings reproduce every default site to within 1e−10 mm.
The published knot intervals, scaled to first interval one, match square
roots of chord lengths within 1e−11. Each cubic span uses four Bézier
controls. Differencing them and scaling by the span length gives matching
first and second derivatives. The third derivative jumps by less than
4e−13 at the first and last interior knots and more than 2.7 everywhere
else. This identifies not-a-knot ends in both examples.

## PartUp diagnostic

On 0.2.8 at 57c7ebded570d19e057af37f8343a8e4748caf69 (Linux x86-64
SHA-256 9312b4409c03bd5c8252509a535ee2c82e57075914e400f3ec76d3ea10829267)
the exported first two knot increments for the short rib are √149 and
√181, the chord lengths. The relative spacing differs from the public
curves. The following volumes are for the isolated tests in mm³.

| Test | Centripetal not-a-knot | Quiddity 0.7.3 | OCCT 7.8.1 |
|---|---:|---:|---:|
| Original arch | 355.246710825 | 354.331371456 | 354.331371457 |
| Short rib | 10106.386640955 | 10107.870549664 | 10107.870549672 |
| Tall rib | 16134.351898782 | 16134.203734963 | 16134.203734944 |

Integrate (x dy − y dx)/2 on each cubic and the straight closures, then
multiply by depth 2. Direct integration of the four published splines
with the same diagnostic closures agrees with the independent interpolation
calculation within 2e−11 mm³. The asymmetric arch below is an original
test of that inferred rule. Only the two ribs have direct public matches.

Save as arch.part and run `partup build arch.part -o arch.step`.
Please check both the implementation and the Partdown 3 profile guide.
Keep the distinction from closed plots, spatial hoses and four-point paths.
These observations do not establish general Partdown 2 behaviour.

~~~text
partdown 3
part "Uneven arch" {
  sketch panel on xy {
    outline = path([0, 0], line([24 mm, 0]), line([24 mm, 3 mm]),
      spline([[22 mm, 6 mm], [17 mm, 7 mm], [14 mm, 9 mm], [11 mm, 10 mm],
              [8 mm, 8 mm], [5 mm, 7 mm], [1 mm, 6 mm], [0, 4 mm]]))
  }
  rib = extrude(panel, 2 mm)
}
~~~

## Scope and reproduction

[PartUp #175](https://github.com/pzfreo/partup/issues/175) tracks the
compiler and documentation. The curves are open planar cubics. They
provide neither a weighted conic segment nor a quintic span, a spatial
sweep path with prescribed controls, or a method for carrying a finish
across a smooth join. The Springcraft programs and marks stay unchanged.

[Short rib](120.part) and [tall rib](220.part) are adaptations under the
licence above. [The public check](check.mjs) verifies the STEP digests.
[The independent calculation](arch.mjs) solves for second derivatives
using equal third derivatives across the first and last interior joints.
For comparison it also evaluates natural ends and two other spacings.

Download both linked STEP files as leg-short.step and leg-tall.step in
DATA. Use the pinned PARTUP and a fresh OUT directory. From the root run

~~~bash
d=evidence/discovery/dec26/legs
node "$d/check.mjs" "$DATA/leg-short.step" "$DATA/leg-tall.step"
node "$d/arch.mjs"
for name in arch 120 220; do
  file="$OUT/$name.step"
  "$PARTUP" build "$d/$name.part" -o "$file"
  target/release/examples/inspect_export "$file"
  printf '%s\n' "$file" mass | target/release/occt-measure
done
~~~

### Other sources screened on 2026-12-26 UTC

* [Printable camera drone](https://github.com/ahmedaljafari/printable-camera-drone/tree/42d90c6a07c1a4332aaefce60cb53f53f8b1baea/cad/source),
  42d90c6a07c1a4332aaefce60cb53f53f8b1baea, 2026-12-26, MIT.
  The 21 version 3 designs include a mirrored feature across yz and
  scalar finishes. They do not establish an arbitrary solid matrix.
* [Labrax second design](https://github.com/devidodu55/labrax-matx/tree/439b2ba4bdc8f8986078ac67deafb3b4ace99488/v2/sources),
  439b2ba4bdc8f8986078ac67deafb3b4ace99488, 2026-12-26, no licence
  identified. Read only. All 12 use Partdown 3 despite the directory
  name. The calls include cuts, holes and extrusions. Neither screen
  found direct box, sphere, cone or torus calls. No STEP measurement
  from these two repositories was used.
