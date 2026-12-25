# Public design changes on 25 December 2026 UTC

[49 repository snapshots](snapshots.csv) · [214 file revisions](files.csv)

Compared the 40 public repositories of the [previous survey](../README.md)
against their pinned revisions and checked nine additional leads. Public
GitHub commit searches since 24 December included Partdown, Claude 3D
Builds, part.txt, asm.txt and 3D Builds with STEP or models. This is a
sample of indexed repositories and default branches. Commit dates are
snapshot dates. A newly observed path can be a rename or an older design.

| Scope | Partdown 2 | Partdown 3 | STEP |
|---|---:|---:|---:|
| Added paths in previously sampled repositories | 65 | 0 | 10 |
| Modified paths in previously sampled repositories | 55 | 0 | 3 |
| New to this survey | 0 | 79 | 2 |

Compared Git blob IDs for .part and .asm with optional .txt and .step
or .stp, ignoring case. Verified all 214 downloaded files against the
tree blob IDs. The file register gives immutable links, UTC timestamps,
root licence observations and SHA-256 digests. The calls column is a
lexical screen of selected names. Root licences do not settle the rights
to individual files. No third-party file contents are redistributed.

## What can be tested

* [Three corner witnesses](https://github.com/rjbarbour/aprilia-450/blob/5a8b660c69e1249ff3312cb75b626481f515745f/model/source/case_left.part.txt#L125-L126)
  and [two bearing edges](https://github.com/rjbarbour/aprilia-450/blob/5a8b660c69e1249ff3312cb75b626481f515745f/model/source/roller_bearing_nj.part.txt#L16)
  support adding edge selections for a single fillet or chamfer.
  The [original controls](../../../diagnostics/edge-addition/issue.md)
  reproduce [UpPart #16](https://github.com/pzfreo/uppart/issues/16).
  Six leaning-wall post and hole inputs each supply three points in
  one fillet call. The parser blocks this route. A future check must
  still verify the intended three edges and the simultaneous treatment.
* [Face plate](https://github.com/starbucks005-alt/etl-lab/blob/0dfba3935868e6745859b5e3118919f703664e51/al-panel/3D_printer_files/scripts/copper_v4/face_plate.part.txt#L11-L29)
  shows a grid of measured triples used with skin and thickness.
  The [flat control](../../../diagnostics/skin-grid/issue.md) reproduces
  [UpPart #17](https://github.com/pzfreo/uppart/issues/17).
  The 40 slabs need a specified bicubic height field. The example leaves
  open whether the grid represents samples or control points and how
  thickness is applied. No slab has been scored on this evidence.
* The new spline calls still lack a degree and knot vector. All 60
  spline-prism inputs have degree three and uniformly spaced knots.
  In an [original black-box probe](../../../diagnostics/spline-path/curve.part)
  the supplied c310fa9 CLI exported a clamped cubic with distinct knots
  0, √8, √8 + √5, √8 + 2√5 and multiplicities 4,1,1,4. These are
  cumulative chord lengths. This describes one compiler result only.
  Passing Springcraft control points directly as this list has no
  mathematical justification.
* [Two setbacks with an along face](https://github.com/thanhtranarch/T3LabLite/blob/8afdacca6aec28e3fdde9dec5240a9f07ec7e65d/lite_guard/fixtures/3d_builds/more/plate.part.txt#L7)
  appear in a **version 3** fixture. Keep that lead separate from Partdown 2.

## STEP pairing

The 13 workshop exports include three revisions and ten additions.
The STEP product names and source filenames alone did not establish
a new matched Partdown 2 example for the target operations. For example,
the [fascia export](https://github.com/simonfelding/workshop/blob/c008972f236cc6a5dbfef7e08ae06f2aaf107675/projects/madpakkemaskine/exports/fascia.step)
names a Madpakkemaskine assembly rather than a standalone fascia.
The two personal-manufacturing STEP paths belong to other examples.
No STEP geometry was attributed to either new parser form.
