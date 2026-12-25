# Partdown 2 capability review, 25 December 2026 UTC

The [family register](families.csv) covers 891 earlier assessments in
79 families. One family has two kinds of face edits. The 867 raw
unsupported verdicts and 24 raw passes with creased loft joins are
unchanged. **All 891 fall in B.** None has an affirmative prohibition
in the surveyed material. They remain open to better evidence.

| Label | What the evidence supports | Earlier 891 |
|---|---|---:|
| A | A documented language rule excludes the requested operation | 0 |
| B | No public evidence either way for the complete operation | 891 |
| C | The language has a public form our translator lacks | 0 |

The separate [translator audit](translations.csv) uses IDs and reason
labels from the [archived standalone index](https://github.com/pzfreo/partdown-conformance/blob/842f4148287f0a25fa99931ab70264f980f0509d/results/standalone/outcomes.csv).
Only the current suite and the [new ledger](../../../results/README.md)
supply scores. The before column is the translation status at e3be7353c.
The audit identified C gaps **outside** the 891. An ID with a translated
request still requires a test, and an untested ID has no judge verdict.

## Edges first

| Historical reason | Direct selector present | Verified passes through round 70 | Awaiting test |
|---|---:|---:|---:|
| Need aligned arms | 187 | 77 | 110 |
| Edge selection on a composite | 142 | 64 | 78 |
| Nonpolygonal edge selection | 124 | 86 | 38 |

Each of the 453 IDs has a file with `edges(near: …)`. The current body
determines the selected edge. The point comes from Springcraft. No
aligned-box decomposition, polygonal approximation or construction
history lookup is required. A sum of selections passes multiple witnesses
to one finish. [Round 68](../../../results/pilot68/README.md) verified
all 26 cases of three families. [Round 70](../../../results/pilot70/README.md)
added 17 passes for a total of 227. The other 226 await testing. A selector alone cannot specify an
independent second setback, a varying radius or the surface of a G2 blend.

[Twenty public Partdown 2 files](near.csv) in four design repositories
were checked by SHA-256. The fifth Partdown 2 repository in this audit is
[PartUp's public finishing guide](https://github.com/pzfreo/partup/blob/f8f33bf6124763b7e5930b10a8d64ea7ac598646/docs/guide/partdown-2/reference/finishes.md#L116).
The separate [House-3d grille](https://github.com/123avihai-collab/House-3d/blob/13a70e0ba16016213d6ffe520227f8871219bc84/tools/hvac/units-3d/out_grille.part.txt#L22)
uses the same spelling in version 3. See files.csv for provenance.
The counts use the first standalone obstacle, so a later composite
chamfer in an aligned-arms chain does not count twice.

## Loft, helix and partial revolution

* Of 104 old labels containing loft, 82 have loft programs. They include
  30 ruled lofts, 28 equal-section lofts and 24 varying profiles.
  Four of the equal-section programs had been missing because the
  translator rejected every rational quadratic. It now accepts a complete
  [ellipse](https://github.com/pzfreo/partup/blob/f8f33bf6124763b7e5930b10a8d64ea7ac598646/docs/guide/partdown-2/reference/profiles.md#L68-L77)
  encoded by four exact quarters. The remaining 22 labels cover 11
  periodic spline loft caps and 11 sweep caps with a shared test name.
* All 30 helical sweeps had a translator gap. The [helical section guide](https://github.com/pzfreo/partup/blob/f8f33bf6124763b7e5930b10a8d64ea7ac598646/docs/guide/partdown-2/reference/sweeps.md#L132-L160)
  specifies rotation plus translation about a named axis. See the
  [public design observations](../helical-motion.md). Mapping this
  constructor also supplied programs for 23 further IDs. Those extra
  programs have no inferred verdict.
* All 26 old partial revolution obstructions have an explicit angle.
  The [signed local angle](../../README.md#signed-partial-turns-about-local-y)
  is essential for moved operands. Twenty-three passed earlier. The
  remaining three tangent-to-axis cases passed in [pilot 69](../../../results/pilot69/README.md).
  Nine other tangent-to-axis cases have different profile requirements.
* [Plane clipping](https://github.com/pzfreo/partup/blob/f8f33bf6124763b7e5930b10a8d64ea7ac598646/docs/guide/partdown-2/reference/features.md#L199-L214)
  documents both halves of a split. The principal plane example does not establish
  support for arbitrary normals. [Round 70](../../../results/pilot70/README.md)
  keeps the three rejected probes separate. The 30 additional oblique
  requests are B, outside the original 891.

## Evidence reviewed for B

| Requests | IDs | What is still missing |
|---|---:|---|
| [Profiles](../../profile-gaps.md) and [spline operands](../../operation-gaps.md) | 141 | 129 periodic control splines with knots and 12 parabolic or hyperbolic arcs with rational weights. The new full ellipse form covers neither. |
| [Height-field stock](../../operation-gaps.md) | 121 | A bicubic coefficient grid with specified knots and an independent planar floor. The guide's slab has a thickness and its skin thickens a point grid symmetrically. |
| [Offsets and asymmetric chamfers](../../solid-edit-gaps.md) | 257 | 149 whole-solid offsets, 78 face offsets and 30 bevels with two independently assigned setbacks. Region offsets and single-distance bevels have different inputs. |
| [Other face edits](../../operation-gaps.md) | 180 | 64 drafts of existing selected faces about a neutral plane, 56 rigid face moves and 60 deletions with healing. Extrusion draft acts during construction. |
| [Blends](../../blend-gaps.md) | 168 | Conic, G2, face-to-face, setback, full round and variable-radius controls. Stopping edge propagation does not set these parameters. |
| [Varying smooth lofts](../../../results/pilot44/README.md) | 24 | A guarantee of tangent continuity or a smooth interpolation mode. All 51 measured interior joins had creases. |

## Search boundaries and provenance

Checked the [PartUp reference](https://github.com/pzfreo/partup/tree/f8f33bf6124763b7e5930b10a8d64ea7ac598646/docs/guide/partdown-2/reference)
at f8f33bf6124763b7e5930b10a8d64ea7ac598646, committed 2026-12-25
23:06:14 UTC, [Apache-2.0](https://github.com/pzfreo/partup/blob/f8f33bf6124763b7e5930b10a8d64ea7ac598646/LICENSE).
The [blob list](reference.tsv) pins the index, eleven chapters and ZIP
containing 114 Partdown 2 examples and one dependency. Eleven Markdown
files and the ZIP changed since e6ebf4b7. The reference describes one
implementation and includes some post-0.2.5 forms.

[Public GitHub survey](survey.csv) of 49 previous repositories and seven
new leads, including public commit searches for Partdown and 3D Builds.
One repository returned 404. [Changed paths and new snapshots](files.csv)
record 3 Partdown 2, 809 Partdown 3 and 301 STEP files verified against
Git blob IDs. Paths can share blobs. The screening used version headers,
operation names and arguments. No new matched STEP semantics are claimed.
Version 3 examples remain separate. Dates are snapshot dates and all
access was on 2026-12-25 UTC. Repository licences may not cover every
design. No third-party content is redistributed.

## Follow-up on complete ellipse outlines

A second encoding uses exact cardinal coordinates. The [42 affected
IDs](ellipses.csv) were outside the 891. These are C for the profile
translation at 91f7889ff. All 42 now have direct ellipse profiles.
Thirty-two gained complete primary programs. Ten still need two
independent bevel setbacks, even though their stock is now represented.
See [the exact identity and pilot](../../../results/pilot71/README.md).
The profile label is separate from the current whole-case review.

## Distinguishing evidence from coverage

Through round 71 the original 891 and 30 oblique splits have label B.
Of those 921, 897 have a raw unsupported verdict. Another 24 are
smooth lofts with raw passes that did not test continuity. The 57
earlier C cases and 42 later C profiles are distinct IDs. They supplied
89 complete program sets and ten additional stocks. There is no
confirmed A in this review.

The remaining 936 untested IDs with an incomplete or missing translation
still need individual triage. These are outside the counts above. The
source inventory reports 3,384 IDs with primary programs. This is a
source availability figure, not a language expressivity percentage.
