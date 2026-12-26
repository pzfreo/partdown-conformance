# Public design search, 24 December 2026 UTC

> **RAVEN-AMPS evidence hold.** Its source, STEP, measurements, dates and
> mixed survey totals are unconfirmed. Do not retrieve, replay or reuse.
> See the [affected rows, notes and tests](../holds/RAVEN.md).

[Rigid placement and paired draft evidence, 26 December](placements/README.md)

See also the [December edit and STEP import evidence](edits/README.md).

[25 December follow-up](dec25/README.md)

[26 December public sources and paired skin measurements](dec26/README.md)

[Repository snapshots](snapshots.csv) · [Added paths](additions.csv) ·
[Partdown 2 leads](candidates.csv) · [Three published pairs](pairs.csv)

The sample combines repositories in the public language registers with
design repositories located by public commit searches for Partdown,
.part.txt CAD and Claude 3D Builds. It covers 40 repositories. For each
pinned snapshot the comparison point is the latest reachable commit
through 23 December 23:59:59 UTC, or an empty tree if there was none.
The date column gives the snapshot commit time. Added paths can include
renames and earlier work newly uploaded. The search cannot establish
first authorship, publication time or global completeness.

The trees contained 5,799 part and assembly paths and 413 STEP paths.
There were 465 additional part paths, 33 assembly paths and 31 STEP paths.
Of the 498 source additions, 481 declare Partdown 2 and 17 declare Partdown 3.
File suffixes include .part and .asm with optional .txt, and .step or .stp.
A STEP listing alone establishes neither provenance as a Partdown export
nor a match to any particular source. No match was assumed across versions.

The [public register](https://github.com/pzfreo/partup/blob/main/docs/language-sources.tsv)
and [December additions](https://github.com/pzfreo/partup/blob/main/docs/dec24-designs.tsv)
used for deduplication had SHA-256 digests
`4a72245155981a9153b68a63a314b63aaf57dca9aee67afe9da4762153eaa1c8`
and `b97683af53ef4244ed9d6cb0e7af45b82ebf89ebd0887677cb22d67e1ae496fb`.
The text search identified 5,369 distinct unregistered Partdown 2 texts.
The candidate index retains 942 unique hashes with relevant call sites.
It lists 1-based line numbers after ignoring // comments and quoted text.
This lexical screen may include incidental matches. One design can contain
several calls. New path flags apply to the selected copy of each text.

| Call | Distinct candidate texts | Question for independent tests |
| --- | ---: | --- |
| spline | 114 | Interpolation, endpoint tangents, knots and control weights |
| loft | 85 | Interpolation and section correspondence |
| ellipse | 39 | Full axes versus radii and transformations |
| helix | 30 | Distinguish tube centreline, swept section and helical cut |
| sweep | 27 | Corner treatment, section transport and twist |
| shell | 15 | Opening selectors and inward offsets |

For example the [shuttlecock](https://github.com/gerardoortega74-rgb/volante-de-badminton-3d/blob/7beab763981e05a3464361725a39c6c428eeb160/project/cuerpo.part.txt#L26)
uses a spline within a path and a two-section loft. The
[clutch spring](https://github.com/rjbarbour/aprilia-450/blob/41f70276675b1f35692d03712c137ec335c78a0f/model/source/clutch_spring.part.txt#L16)
uses a tube on a helix with an explicit frame. The
[pen spring](https://github.com/socraticstatic/analog-teardowns/blob/a29a621f4312fe811a10ee62d654877bd1e1c343/fountain-pen/models/capless/spring.part.txt#L7)
sweeps a sketch. These forms do not establish arbitrary screw motion or
the spline basis needed by Springcraft. No new syntax was admitted to the suite.

## Direct observations from published pairs

See [pairs.csv](pairs.csv) for both links, revision, UTC date, repository
licence and SHA-256 for each observation. Licence entries describe root
notices where detected. Additional terms can apply to individual designs.
Unknown rights remain unknown. No third-party designs or STEP files are
redistributed. Only publicly posted artifacts were read for these observations.

* **Two rings, Base.** Lines 7–12 define a 3 mm wall, extruding from
  x = −272 to 211 and opening the top. In the published assembly, product
  #36319 leads via #36330 and #36331 to solid #37096. Outer corners
  #36344–#36358 give x extrema −272 and 211, rear y = 211, floor z = 8
  and rim z = 124. Inner vertices #36336, #36338 and #36418 give x = −269
  and 208, y = 208 and z = 11. The interior meets the rim at z = 124.
  This supports an inward wall and a top opening in this orientation.
* **Edge corner.** The tab operation chamfers the start rim by 0.5 mm.
  Published vertices #89 and #91 on the tab side are at z = 0.5 and 4 mm
  at the same x and y. This supports the setback on the start side.
  It does not resolve selection on arbitrary joined edges.
> **Unconfirmed.** The following knob observation is excluded.

* **Encoder knob, Partdown 3 only.** The published file has a radius 18
  cylinder and 30 cylindrical surfaces of radius 1.6, consistent with
  the 36 mm stock and 30 repeated 3.2 mm flute cutters. No Partdown 2
  inference follows from this version. The hardware is proprietary.

Use published evidence under [the clean-room policy](../../CLEAN_ROOM.md).
Private results and exports from our own ShapeKit runs remain excluded.

## Earliest version 3 evidence located

> **Unconfirmed.** This section cannot establish a release date or verify use.

The first [RAVEN AMPS CAD commit](https://github.com/HermiTech-L3C/RAVEN-AMPS/commit/e7bdb30f4bc8b0554663903a45d4ba58c56df125)
is dated 24 December 2026 at 19:40:05 UTC. Twelve same-name source and STEP
pairs in cad/source and cad/step were present at that revision. All twelve
source headers declare Partdown 3. The earliest STEP header timestamp in
that group is 19:37:36 UTC for the [cover source](https://github.com/HermiTech-L3C/RAVEN-AMPS/blob/e7bdb30f4bc8b0554663903a45d4ba58c56df125/cad/source/cover.part#L1)
and its [published export](https://github.com/HermiTech-L3C/RAVEN-AMPS/blob/e7bdb30f4bc8b0554663903a45d4ba58c56df125/cad/step/cover.step#L4).
The [hardware licence](https://github.com/HermiTech-L3C/RAVEN-AMPS/blob/e7bdb30f4bc8b0554663903a45d4ba58c56df125/LICENSE)
reserves all rights. Commit and export timestamps establish evidence of use.
No official Partdown 3 release date was located in the public search.

[Helical motion follow-up](helical-motion.md) records the thread and spring evidence and the limits of the screw construction.

## Follow-up on planar profiles

The ellipse diagnostic (archive `842f41482:diagnostics/ellipse/issue.md`) records
independent use of a centred extrusion and a dimensioned ring. The
ring's specified axial clearance and band width support full width and
height arguments. This still leaves weighted partial arcs open.

A second scan read the 114 linked Partdown 2 texts marked `spline@` in
[candidates.csv](candidates.csv) at their listed commits. Looking for
identifier-plus-colon arguments inside balanced `spline(...)` calls
found only `smooth:` (22 occurrences). There was no explicit knot
vector, degree, weight or control-point keyword. This lexical check
cannot determine what a positional point list means. The
original path test (archive `842f41482:diagnostics/spline-path/issue.md`) isolates
the parser failure without choosing a basis for curved segments.
The two examples in each diagnostic link to the precise source lines
and include snapshot dates and repository licence information. Neither
diagnostic uses a locally compiled output to infer language rules.

## Loft, sweep and edge selection follow-up

The same lexical scan over the pinned candidates found 463 list-form
loft calls in 85 files, 437 with two sections and 26 with more. No
named interpolation argument was present. In 27 files, 50 sweep
calls included a bend argument and four included a helix. None
specified twist. A single bend radius does not establish a way to
control two different radii on adjoining turns. See the independent
waist control (archive `842f41482:diagnostics/loft/README.md`) for the separate
question of smoothness through circular sections.

A review of the 176 fillet candidates located explicit feature pairs
with a concavity filter in mounting hardware and an unfiltered pair
of port cuts in a cylinder head. The pedestal reproduction (archive `842f41482:diagnostics/feature-pair/issue.md`)
contains the three links and their provenance. These designs select
edges by feature identity. No coordinate selector is inferred.

## PartUp evidence follow-up, 25 December 2026

[Issue 83](https://github.com/pzfreo/partup/issues/83) records the
Partdown 2 shell and chamfer pairs above and the [interacting
rounds](dec25/README.md#additional-public-designs-and-two-matching-exports).
[Issue 84](https://github.com/pzfreo/partup/issues/84) records the knob
separately for Partdown 3. [Issue 80](https://github.com/pzfreo/partup/issues/80)
already includes the published [STEP import pair](edits/README.md).

### Partdown 3 dimensions checked on 25 December 2026 UTC

> **Unconfirmed. Do not run the following historical instructions.**
> See the [hold register](../holds/RAVEN.md).

[Six immutable links and file digests](version3-pairs.csv) ·
[Spin positions](https://github.com/pzfreo/partup/issues/84#issuecomment-8075248631) ·
[Tray and key evidence](https://github.com/pzfreo/partup/issues/85)

Place the six published files in one folder under their original names.
Run `python3 -B evidence/discovery/check_version3.py FOLDER`.
The checker verifies all hashes before inspecting published STEP entities.
The hardware licence reserves all rights. No files are redistributed.

* The knob flute axes match all 30 positions at 12° intervals from +X,
  radius 18.4 mm. Symmetry leaves enumeration direction open.
* Flush 116 and 25 mm flange heights measure from the underside. A 14 mm
  inset shortens each end by 14 mm. The two grids straddle their centres
  by half a step. One sheet thickness cannot establish a bend law.
* Both three-point power key arcs have offsets of ±0.6 mm. The second
  arc preserves a centre displacement of about 0.000214286 mm in each
  coordinate implied by the rounded endpoint. The slot's end centres
  coincide with the given endpoints.

These observations are specific to Partdown 3 and add no Springcraft credit.
