# Partdown 2 capability review, 25 December 2026 UTC

The [family register](families.csv) covers 891 earlier assessments in
79 families. One family has two kinds of face edits. The 867 raw
unsupported verdicts and 24 original passes with creased loft joins are
archived. All 24 lofts failed the later [normal-enabled retest](../../../results/pilot44/README.md#normal-enabled-retest). All 891 were initially in B. On 26 December the
[inward offset confirmations](../../../pilots/offset/README.md) moved seven
to Pass. The [published circular loft](../loft/README.md) moved another
24 to PartUp issue, leaving 860. Six [parabolic profiles](../../../pilots/parabolic/README.md) then passed, leaving 854 in B from this historical register.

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

| Historical reason | Direct selector present | Verified passes through round 135 | Timeouts | Failures under review | PartUp issues | Awaiting test |
|---|---:|---:|---:|---:|---:|---:|
| Need aligned arms | 187 | 184 | 1 | 2 | 0 | 0 |
| Edge selection on a composite | 142 | 135 | 3 | 2 | 2 | 0 |
| Nonpolygonal edge selection | 124 | 121 | 0 | 0 | 3 | 0 |

Each of the 453 IDs has a file with `edges(near: …)`. The current body
determines the selected edge. The point comes from Springcraft. No
aligned-box decomposition, polygonal approximation or construction
history lookup is required. A sum of selections passes multiple witnesses
to one finish. [Round 68](../../../results/pilot68/README.md) verified
all 26 cases of three families. [Round 70](../../../results/pilot70/README.md)
added 17 passes for a total of 227. Rounds 73–76 bring the total to
307 passes. Round 92 brings this to 311 passes. Through round 135 all 453
have been assessed. There are 440 passes, four volume timeouts,
two crease failures, a [ring chamfer](../../../results/pilot128/README.md)
and a [ring fillet](../../../results/pilot130/README.md) under review,
three [subsequent shell refusals](../../../results/pilot79/README.md)
and two [cross-drilled boss failures](../../../results/pilot130/README.md#cross-drilled-boss).
The three shell refusals occurred after successful edge edits.
The [argument audit](../../../tests/selectors.rs)
checked all 1,000 points and 548 sizes exactly, including 179 multiple-edge
edits. A selector alone cannot specify an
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
  requests outside the original 891 now pass using placed imports.

## Evidence reviewed for B

| Requests | IDs | What is still missing |
|---|---:|---|
| [Profiles](../../profile-gaps.md) and [spline operands](../../operation-gaps.md) | 141 | 129 periodic control splines with knots and 12 parabolic or hyperbolic arcs with rational weights. The new full ellipse form covers neither. |
| [Height-field stock](../../operation-gaps.md) | 121 | A bicubic coefficient grid with specified knots and an independent planar floor. The guide's slab has a thickness and its skin thickens a point grid symmetrically. |
| [Offsets and asymmetric chamfers](../../solid-edit-gaps.md) | 257 | 149 whole-solid offsets, 78 face offsets and 30 bevels with two independently assigned setbacks. Region offsets and single-distance bevels have different inputs. |
| [Other face edits](../../operation-gaps.md) | 180 | 64 drafts of existing selected faces about a neutral plane, 56 rigid face moves and 60 deletions with healing. Extrusion draft acts during construction. |
| [Blends](../../blend-gaps.md) | 168 | Conic, G2, face-to-face, setback, full round and variable-radius controls. Stopping edge propagation does not set these parameters. |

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
Sixty gained complete primary programs. Ten still need two
independent bevel setbacks, even though their stock is now represented.
See [the exact identity and pilot](../../../results/pilot71/README.md).
The profile label is separate from the current whole-case review.

## Distinguishing evidence from coverage

Through round 74 the original 891 and 30 oblique splits have label B.
Of those 921, 897 have a raw unsupported verdict. Another 24 are
smooth lofts whose initial passes omitted continuity and whose retests failed Q7. The 57
earlier C cases and 42 later C profiles are distinct IDs. They supplied
89 complete program sets and ten additional stocks. There is no
confirmed A in this review.

Through round 83, [16 repeated-vertex cases](../../../results/pilot82/README.md)
bring B to 937. These have programs, but the public evidence does not
settle how a sketch treats material regions meeting at a point.
[Single-bend sweeps](../../../results/pilot77/README.md) and [terminal
bends](../../../results/pilot81/README.md) added 21 complete program sets.
[Straight twists](paths-and-matrices.md) and [direct cylinders](cylinders.md)
add eight and 22 complete sets respectively, all in Partdown 2.
[Elliptical meridians](../meridians/README.md) add 33 more primary
program sets and three stocks awaiting two-distance chamfers.
The [paths and matrices](paths-and-matrices.md) account for 145 further B
requests and [constructors and batches](constructors-and-batches.md)
account for 117. Three [cap chamfers](../../../results/pilot90/README.md)
need two distances and a reference face. [Round 104](../../../results/pilot104/README.md)
adds 27 invalid requests. [Round 111](../../../results/pilot111/README.md)
adds 21 cases with distinct edge radii, spline outlines or closed
shells. Rounds 112–128 add 494 further B, including the
[assembly and drawing requests](assembly-checks.md). See the [per-round
reviews](../../../results/README.md) for the missing arguments and
operations. Rounds 129–135 add four [sewing requests](../../../results/pilot129/README.md),
one [plate cam](../../../results/pilot132/README.md) and ten
[gears or inserts](../../../results/pilot133/README.md). The assessed
total in B was 1,759 before the 26 December review. All 5,217 IDs have a record, including the 3,768
with primary programs. The [placement retests](../placements/README.md) resolved 40 and [harness queries](../../../results/measurements.md) account for 131. The [32 mirror joins](../../../results/pilot86/README.md) also passed. This left 1,556 in B. The [clipped profile retests](../../../pilots/clipped/README.md) added six passes and [elliptical axis crossings](../../../pilots/axis/README.md) added two, leaving 1,548. The [standalone placement review](../../../results/pilot86/README.md#standalone-rigid-motions) resolved 27 more, leaving 1,521. [Splits in plane coordinates](../../../results/pilot70/README.md#split-in-plane-coordinates) resolved 30 more, leaving 1,491. [Opposite knurl winds](../../../results/pilot133/README.md#opposite-knurl-winds) resolved both inserts, leaving 1,489. [Inward side offsets](../../../pilots/offset/README.md) resolved seven, leaving 1,482. The [paired wing loft](../loft/README.md) accounts for 24 further IDs, leaving 1,458.


## Argument review and version separation, 25 December 2026 UTC

A second screen of distinct source contents in the [original snapshots](../snapshots.csv),
[day 25 revisions](../dec25/files.csv) and [later survey](files.csv)
found 5,826 version 2 and 873 version 3 sources with matching headers.
The counts are lexical calls in those texts. Reading top-level arguments
with nested lists preserved found the following.

* Of 308 version 2 offsets, 288 two-argument calls were inside sketches.
  Twelve outside used polygon or profile expressions. All eight edits of
  faces provided bounding sketches, including six in the [bow](https://github.com/makesgamessteve-hash/fukuruma/blob/efa033feb4ac78a6abd2fe620bc20836355c043b/tools/models/jump_ship/bow.part.txt#L33-L41)
  (23 December 2026, MIT) and two in the [face plate](../../solid-edit-gaps.md).
  No direct mapping for 149 solid offsets or 78 whole-face edits followed.
* Of 403 fillet and 207 chamfer calls, seven apparent list arguments
  index a list by style to obtain a single value, as in the [housing](https://github.com/mwolf1989/gastrogarden/blob/0b6fcb41eaeca883e39bb74b3f93f7eaafd6bc2c/3d-druck/quelle_gn1_6/partdown/gehaeuse.part.txt#L56)
  (23 December 2026, MIT). All three additional named arguments were
  run_on. The 534 loft calls passed a single list. No continuity rule
  can be inferred from the number of arguments.
* Of 605 partially translated IDs in the earlier 891, 154 need an edge
  plus a special treatment. These include 30 two-distance chamfers, 36
  variable fillets, 24 G2, 24 conic and 40 setback blends. The other 451
  comprise 149 whole-body offsets, 258 face edits and 44 face blends.
  The [version 3 pilots](../../../pilots/v3/README.md) explore the two-distance
  case separately. No version 2 verdict changes.
* Seven further [PartCAD fixtures](https://github.com/partcad/partcad-3d-builds/tree/62791fb8f6d6bdc8419730d6885f72a7392fd8f9/tests)
  (24 December 2026, Apache-2.0) declare version 2. None uses these finishes,
  lofts or offsets. No paired STEP here.

The [updated feature guide](https://github.com/pzfreo/partup/blob/1c9884b5c9ca3851a5b67282f9b3f691965f129f/docs/guide/partdown-2/reference/features.md#L41)
(25 December 2026, Apache-2.0) describes draft during extrusion or a
blind cut. Springcraft requests draft of existing faces. Only
drafts-c92097cfdb286424 selects all four walls among 64 requests.
Rebuilding even that stock as a tapered extrusion would bypass the
[requested edit](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L1296-L1300).
All links above were accessed on 25 December 2026 UTC.

## Input requirements after the conic retests, 26 December 2026 UTC

This [446-ID audit](input-requirements.csv) reads operand A from each
record for profiles and slabs, and the request sequence for offsets.
It covers the three largest first gaps and every remaining rational
conic first gap. It includes no expected solids. The parameter column
reports the degree, maximum interior knot multiplicity, number of
offset calls, or number of conic segments in A, as appropriate.

| First gap | IDs | What a new example would need to settle |
|---|---:|---|
| [Periodic control splines](../../profile-gaps.md) | 152 | 141 cubic, six linear, three quadratic and two quintic profiles. The [path guide](https://github.com/pzfreo/partup/blob/1c9884b5c9ca3851a5b67282f9b3f691965f129f/docs/guide/partdown-2/reference/paths.md#interpolating-splines) describes interpolated samples. The required inputs are controls, knots and degree. |
| [Whole-solid offsets](../../solid-edit-gaps.md) | 149 | 129 single offsets and 20 successive pairs. A sketch expansion does not show how the result wraps around the top and bottom of a finite solid. |
| [Height-field slabs](../../operation-gaps.md) | 121 | 59 single bicubic patches, 52 with simple interior knots and ten with a double interior knot. Even the single patches require coefficients and a planar floor. The [published skin](../dec26/README.md#paired-skin-evidence) uses a different construction. |
| [Rational conics](../../profile-gaps.md#rational-conics) | 24 | six asymmetric parabolic inputs, ten hyperbolic and eight [gear cases](../../../results/pilot133/README.md) with 252–560 elliptic segments in operand A. Individual tooth flanks require the actual weights and control points. |

The cited Partdown 2 path guide is Apache-2.0, commit
1c9884b5c9ca3851a5b67282f9b3f691965f129f dated 25 December 2026,
checked 26 December UTC. The [Springcraft segment definition](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/profile.rs#L26-L36)
gives the conic weight criterion. The [stand-ins](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L348-L358)
apply to primitives. They provide no replacement for individual profile
segments, the coefficient grid or the offset edit.

**Additional operations matter.** 23 cubic spline cases, three sweep cases and three slab
cases still require a [two-distance chamfer](../../../pilots/v3/README.md).
These 29 are outside the 73 cases whose first gap is that edit. Together
102 requests need it. Finding the stock syntax alone would leave
those 29 incomplete. These overlapping requirements add no cases to B.

Reproduce with Bash, awk and jq from the repository root.

~~~sh
d=evidence/discovery/syntax-audit
bash "$d/input-requirements.sh" | cmp - "$d/input-requirements.csv"
~~~
