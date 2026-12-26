# Public Partdown designs checked on 26 December 2026 UTC

GitHub searches for Partdown and Claude 3D Builds in public READMEs and
commit messages led to [34 repository snapshots](snapshots.csv). The
search focused on activity since 25 December and selected design projects.
It is a sample. Neither commit dates nor a cache miss establish the first
publication date of a design.

The pinned trees contained 946 part and assembly paths, including optional
.txt extensions, and 129 STEP paths. Of those source paths, 672 matched Git
blob IDs in the prior public register or local public design cache. The
[screen](files.csv) covers the remaining 274 paths, 255 distinct source
contents, and five published STEP files inspected for possible matches.
All 63 Partdown 2 and 211 Partdown 3 headers were counted separately.
The final column is a lexical search aid, including possible comment
matches. Conclusions below follow from inspecting the specific calls.
The files record revision, commit date, link and root licence where found.
All were accessed on 26 December 2026 UTC. Only the poinsettia STEP was
used for the numerical observations below.

## Partdown 2 first

The 25 version 2 files containing spline calls include both the
[planar clip](https://github.com/junhwi9252-cpu/3d/blob/a1b5eb4dda16998a8590502de194a5ab601f97ed/rc-car/project/clip_black.part.txt)
and [wire centreline](https://github.com/junhwi9252-cpu/3d/blob/a1b5eb4dda16998a8590502de194a5ab601f97ed/rc-car/project/wire_yellow_uno.part.txt#L8).
They pass lists of points. None supplies the degree, periodic control
vertices and knot vector required by [Springcraft](../../profile-gaps.md).
No new version 2 source in this screen established the required solid
offset, face offset or height-field constructor.

## Partdown 3 and the Springcraft requests

* The [water scale skirt](https://github.com/boodskap/water-can-scale/blob/68195c43ee2d8f4dfa11abbe0ff84ed75198aa16/hardware/source/platform.part.txt#L35-L42)
  offsets a rectangle inside a sketch. The [pantry scale](https://github.com/boodskap/pantry-scale/blob/4dd41520eed5d173318fa2f70b8e05e462d9f1c0/hardware/source/top.part.txt#L50)
  and the [tub](https://github.com/captrambo/mjx-hypercar-printable-rc-car/blob/a749bafe09e4e6cc14a9949f551bab7533b9a511/project/tub.part.txt#L25)
  likewise offset profiles. None establishes an edit on an existing
  solid or its selected faces. The tub's [split](https://github.com/captrambo/mjx-hypercar-printable-rc-car/blob/a749bafe09e4e6cc14a9949f551bab7533b9a511/project/tub.part.txt#L62)
  uses xz. Springcraft's [30 splits](../../../results/pilot70/README.md)
  require arbitrary plane origins and normals.
* The [Yeti](https://github.com/Nrico/yeti-buddy/blob/f3a37f10b5edfcda42f9f9e49e6c6edda7fe599b/design/yeti.part.txt#L17-L19)
  and [feet](https://github.com/Nrico/yeti-buddy/blob/f3a37f10b5edfcda42f9f9e49e6c6edda7fe599b/design/feet.part.txt#L20-L21)
  call slab within sculpt, with a planar region, depth and rounding.
  They supply no control net or knots. The identically named
  [Springcraft primitive](../../operation-gaps.md#stock-and-profiles)
  has a planar floor and an independently specified bicubic top.
* The [hub cut](https://github.com/pagarca/ender3-mmx-hub/blob/775f5274287a4852f92d4d4456d7429ff3d7e6e5/src/hub_body.part.txt#L66)
  and plant stems use spatial spline points without the missing periodic
  controls. No version fallback was justified for these requests.

## Paired skin evidence

[PartUp #107](https://github.com/pzfreo/partup/issues/107) records the
finding for the ongoing nonuniform-grid question in #53. This is public
language evidence, separate from compiler defects and benchmark scores.

The [main assembly](https://github.com/az9713/claude-3d-build-poinsettias-stand/blob/0b8697801060ab3a18c6990d4eea458bb8b873db/project/main.asm.txt#L232-L288)
references the [left](https://github.com/az9713/claude-3d-build-poinsettias-stand/blob/0b8697801060ab3a18c6990d4eea458bb8b873db/project/plant_left.asm.txt#L8-L131)
and [right](https://github.com/az9713/claude-3d-build-poinsettias-stand/blob/0b8697801060ab3a18c6990d4eea458bb8b873db/project/plant_right.asm.txt#L11-L179)
plants. These use a [red bract](https://github.com/az9713/claude-3d-build-poinsettias-stand/blob/0b8697801060ab3a18c6990d4eea458bb8b873db/project/bract.part.txt#L7-L11)
and [green leaf](https://github.com/az9713/claude-3d-build-poinsettias-stand/blob/0b8697801060ab3a18c6990d4eea458bb8b873db/project/leaf.part.txt#L7-L11).
The [published STEP](https://github.com/az9713/claude-3d-build-poinsettias-stand/blob/0b8697801060ab3a18c6990d4eea458bb8b873db/exports/poinsettia-stand.step)
has the same assembly title, product names and four matching parameter
sets. All links use revision 0b8697801060ab3a18c6990d4eea458bb8b873db
of 25 December 2026 UTC. No root licence found. No design is redistributed.

| Product | Long, wide, droop (inches) | Surface | Face |
|---|---|---:|---:|
| Red bract | 4.6, 2.7, 0.7 | 19080 | 19886 |
| Red bract.32 | 2.3, 1.2, 0.3 | 20031 | 20845 |
| Green leaf | 4.4, 2.4, 1.5 | 22122 | 22912 |
| Red bract.37 | 3, 1.8, 0.4 | 23147 | 23953 |

Each input grid has seven rows and three columns. The corresponding STEP
surface has nine by five controls and degree three in each direction.
At each pair of distinct knots the [measurement](../../../examples/public_skin.rs)
computes the weighted sum of the STEP controls using the two cubic
basis functions' tensor product. All 84 positions agree with the input
triples converted to millimetres to within 1.6 × 10⁻¹⁴ mm.

At each corner the clamped surface tangents follow adjacent control
differences in increasing parameter order. Their normalized cross
product gives the positive unit normal. The opposite trimmed vertices
lie 0.03 inch (0.762 mm) along its negative direction. The largest
vector residual in the [16 corner measurements](skin.json) is below
2 × 10⁻¹² mm. In particular the displacement has lateral components.

This establishes interpolation at these grid points and normal thickness
at the corners. The knot selection rule, end conditions and behaviour
across the offset interior remain open. The observations give no basis
to treat a supplied height coefficient as a sampled point, to assume
a planar bottom or to transfer the result to version 2. The 121 slab
requests retain label B.

### Reproduce from public files

Run from the repository root. The probe checks all three file hashes
and does not invoke a compiler.

~~~sh
base=https://raw.githubusercontent.com/az9713/claude-3d-build-poinsettias-stand/0b8697801060ab3a18c6990d4eea458bb8b873db
work=$(mktemp -d)
for name in bract leaf; do
  curl -fsSL "$base/project/$name.part.txt" -o "$work/$name.part.txt"
done
curl -fsSL "$base/exports/poinsettia-stand.step" -o "$work/stand.step"
cargo run --release --locked --example public_skin -- \
  "$work/bract.part.txt" "$work/leaf.part.txt" "$work/stand.step" >"$work/skin.json"
diff -u evidence/discovery/dec26/skin.json "$work/skin.json"
~~~

## Open shells on tapered walls

[PartUp #108](https://github.com/pzfreo/partup/issues/108) records this
independent evidence for version 3. The [drip pan](https://github.com/az9713/claude-3d-build-poinsettias-stand/blob/0b8697801060ab3a18c6990d4eea458bb8b873db/project/drip_pan.part.txt#L8-L12)
and [nursery pot](https://github.com/az9713/claude-3d-build-poinsettias-stand/blob/0b8697801060ab3a18c6990d4eea458bb8b873db/project/pot.part.txt#L8-L14)
appear in the same [published assembly](https://github.com/az9713/claude-3d-build-poinsettias-stand/blob/0b8697801060ab3a18c6990d4eea458bb8b873db/exports/poinsettia-stand.step)
as the leaves. Revision 0b8697801060ab3a18c6990d4eea458bb8b873db
was committed on 25 December and accessed on 26 December 2026 UTC.
No root licence was identified. The [probe](../../../examples/public_walls.rs)
checks the three hashes against [the register](files.csv).

In the pan solid #15599 the sketch is at z = 25.4 mm. The 12° positive
draft on the downward extrusion reduces each half-span at z = 0 by
25.4 tan(12°) mm. Points #14949 and #14943 give half-spans of
150.811063334 and 214.311063334 mm. The added rim changes the mouth,
so the comparison uses the original sketch dimensions.

For two parallel planes take the difference of points on them dotted
with the outer unit normal. For two coaxial cones at equal reference
height, multiply the difference in radii by the cosine of the half-angle.
The [eleven face pairs](walls.csv) use the solid's own coordinates.

| Solid | Surfaces | Radial gap (mm) | Normal gap (mm) | Specified wall |
|---|---|---:|---:|---:|
| Pan | Four sides and floor | | 1.270 | 0.05 inch |
| Pan | Four 12° corners | 1.298372555479 | 1.270 | 0.05 inch |
| Pot #16861 | Loft with slope (6.4 − 4.9) / 12 | 1.535860101051 | 1.524 | 0.06 inch |
| Pot #16861 | Floor | | 1.524 | 0.06 inch |

Both parts open the top face. This leaves 37 requests without an opening
and 64 requests for draft applied to existing faces unresolved. The STEP
checks measure public evidence only. They do not score Springcraft cases.

Run after the skin reproduction above in the same shell.

~~~sh
for name in drip_pan pot; do
  curl -fsSL "$base/project/$name.part.txt" -o "$work/$name.part.txt"
done
cargo run --release --locked --example public_walls -- \
  "$work/drip_pan.part.txt" "$work/pot.part.txt" "$work/stand.step" >"$work/walls.csv"
diff -u evidence/discovery/dec26/walls.csv "$work/walls.csv"
~~~

## Follow-up at 05:23 UTC

On 26 December 2026, a public GitHub README search for “Claude 3D
Builds” with pushes since 02:40:36 UTC returned three repositories.
Their complete recursive tree listings contained no .part, .asm, .step
or .stp paths, including .txt suffixes. These were metadata checks only.
No examples from this search change any evidence label.

| Revision | Commit time UTC on 26 December | GitHub repository licence |
|---|---|---|
| [open3dbuilds/open3dbuilds](https://github.com/open3dbuilds/open3dbuilds/tree/cde74c439adfec5b2d692657028ffadadcca0cb6) | 04:21:20 | MIT |
| [nyhxiaoning/open3dbuilds](https://github.com/nyhxiaoning/open3dbuilds/tree/db15ac749b8fa7277362fbc40ec717a7ec9f8a10) | 03:32:32 | MIT |
| [jp0id/garss](https://github.com/jp0id/garss/tree/6bae069798a5ba2b0b6cf2a2c186456e212e4d5a) | 05:12:17 | None identified |

## Follow-up on public repositories, 26 December 2026 UTC

A GitHub repository search for `"partdown" in:readme is:public pushed:>=2026-12-26T03:00:00Z`
returned five design projects alongside the two project repositories.
Compared complete Git trees against [the earlier snapshots](snapshots.csv)
by path and blob ID. No changes to .part, .asm, .step or .stp files
(including .txt suffixes), or to names containing licen, copying or copyright.
All five earlier licence records were MIT. No design contents were needed.

| Revision checked | Commit time UTC on 26 December |
|---|---|
| [Nrico/yeti-buddy](https://github.com/Nrico/yeti-buddy/tree/9fa91085cdbd7bc52a5cbc5128479f0614e56d2c) | 03:46:16 |
| [boodskap/lpg-scale](https://github.com/boodskap/lpg-scale/tree/29941063a995c5e8082f934457663393edfa224f) | 04:28:38 |
| [boodskap/pantry-scale](https://github.com/boodskap/pantry-scale/tree/6b069b80a5c92f621048051f025d69e7d04bc5ec) | 04:28:40 |
| [boodskap/pet-bowl](https://github.com/boodskap/pet-bowl/tree/48294275ec600c0c315b59752afbbba3cda37091) | 04:28:40 |
| [boodskap/water-can-scale](https://github.com/boodskap/water-can-scale/tree/f2a77055145b2d613dcb85b5babcfff2998804ca) | 04:28:50 |

This search cannot exclude examples in other repositories or file formats.

## Aprilia refresh, 26 December 2026 UTC

GitHub README search for “3D Builds” found the updated
[Aprilia tree](https://github.com/rjbarbour/aprilia-450/tree/49d116f6f936ff28f05a27ac6d7e150a6590200d)
at 04:32:55 UTC. Its [licence notice](https://github.com/rjbarbour/aprilia-450/blob/49d116f6f936ff28f05a27ac6d7e150a6590200d/README.md#licence)
states that no licence has been selected. Read only on 26 December.
No STEP files were found. No design contents were retained.

Compared with [the earlier snapshot](https://github.com/rjbarbour/aprilia-450/tree/41f70276675b1f35692d03712c137ec335c78a0f),
121 part or assembly paths under model/source had unfamiliar Git blobs.
All 121 used Partdown 2. The [metadata screen](aprilia.csv) records URLs,
verified blob IDs and selected lexical call names after excluding strings
and line comments. The following observations apply to that revision.

* The [oil pump](https://github.com/rjbarbour/aprilia-450/blob/49d116f6f936ff28f05a27ac6d7e150a6590200d/model/source/oil_pump_inner.part.txt#L10)
  supplies 14 point pairs to a sketch spline. No degree, knot vector or
  control interpretation is specified.
* The [seal](https://github.com/rjbarbour/aprilia-450/blob/49d116f6f936ff28f05a27ac6d7e150a6590200d/model/source/breather_seal.part.txt#L11)
  and [left case](https://github.com/rjbarbour/aprilia-450/blob/49d116f6f936ff28f05a27ac6d7e150a6590200d/model/source/case_left.part.txt#L40-L42)
  show region offsets. Neither establishes offsetting an existing solid.
* The [piston](https://github.com/rjbarbour/aprilia-450/blob/49d116f6f936ff28f05a27ac6d7e150a6590200d/model/source/piston.part.txt#L55-L57)
  mirrors extrusion features across principal planes. This leaves the
  separate reflected solid needed by B25 unresolved. The [rod](https://github.com/rjbarbour/aprilia-450/blob/49d116f6f936ff28f05a27ac6d7e150a6590200d/model/source/rod.part.txt#L87)
  corroborates the principal-plane split call.
* The [head](https://github.com/rjbarbour/aprilia-450/blob/49d116f6f936ff28f05a27ac6d7e150a6590200d/model/source/head.part.txt#L295-L298)
  supplies section lists to loft. There is no named continuity control.

These examples corroborate existing syntax and change no case outcome.

## Follow-up at 08:30 UTC

A GitHub search for public repositories mentioning Partdown in their
README and pushed on 26 December led to [ten design trees](refresh.csv).
Three were already in the register at the same revision. For the five
updated MIT trees, comparing sorted path and Git blob pairs against the
earlier snapshots showed no change in 81 .part or .part.txt files or
21 .step or .stp files (case insensitive). This comparison excludes
assembly files. Two trees with unclassified licences were excluded
from content review. This check yields no new language evidence.

## Additional design survey

The [lamp study](lamp/README.md) compares two published Partdown 2
loft boundaries with three spline parameterizations and checks the
implications for all 152 periodic control spline requests. The survey
counts Partdown 2 and 3 separately.

## Arc winding and raw profiles

The [profile audit](arcs/README.md) covers the three 450° requests,
ten multi-loop constructor requests and a separate source screen of
nine Partdown 2 and three Partdown 3 designs.

## Hardware text bundles and sweep follow-up

26 December 2026 UTC. A public GitHub README search for “3D Builds”
with an MIT licence filter led to [maker-hardware-mounts](https://github.com/mkim1/maker-hardware-mounts/tree/1680499a74a0f3d9a84accbea276dfbf6c3bb1aa).
Its root LICENSE and README identify MIT. The [19 sampled text bundles](mounts.csv)
contain 62 Partdown 3 headers. This selection includes hardware found
by searches for bend, spline, sweep, draft, chamfer and offset. It is
a source-only screen. We used no STEP or generated geometry here.

The table gives one-based line numbers for 22 polygon offsets and 22
draft arguments on extrusions. For example, [CA011](https://github.com/mkim1/maker-hardware-mounts/blob/1680499a74a0f3d9a84accbea276dfbf6c3bb1aa/plugins/maker-hardware-mounts/skills/maker-hardware-mounts/parts/ca011.txt#L33-L35)
offsets a sketch polygon and tapers the extrusion that follows. Neither
line selects a face of existing stock. There is no direct sweep, spline
or draft call in the sampled lines scanned for those function names.
These observations do not resolve per-bend radii or spline control
semantics. Keep Partdown 3 separate.

The [Partdown 2 sweep guide on 0.2.7](https://github.com/pzfreo/partup/blob/bfd49f5ea9fd4b231e33618274abbf58b44f2207/docs/guide/partdown-2/reference/sweeps.md)
(Apache-2.0, 26 December 2026 UTC) matched the earlier [sweep audit](sweeps/README.md)
by Git blob. One scalar bend and interpolation through points leave all
54 open sweep requests unresolved.

The four MIT repositories below each had two changed files since the
[earlier refresh](refresh.csv). The GitHub comparisons showed no changes
to Partdown, assembly, STEP or licence paths.

* [boodskap/lpg-scale](https://github.com/boodskap/lpg-scale/tree/8d063f3bcdd0ccce08c757e27aa3dfc183de03cd) at 2026-12-26T10:41:13Z
* [boodskap/water-can-scale](https://github.com/boodskap/water-can-scale/tree/e30d73b1bb2be15a2143f4a83efa554854ebeb06) at 2026-12-26T10:41:22Z
* [boodskap/pet-bowl](https://github.com/boodskap/pet-bowl/tree/6abc05af262ba6bd1932a79e7ac5a35650bf6311) at 2026-12-26T10:41:15Z
* [boodskap/pantry-scale](https://github.com/boodskap/pantry-scale/tree/f13c260f24a7fc48bfefc795e2be85f3cc2de269) at 2026-12-26T10:41:14Z

### Full hardware mount collection

The [complete survey](mounts/README.md) adds 355 bundles from the same
MIT revision. All 1,226 embedded programs use Partdown 3. The 59 lists
passed to loft cuts contain two sections of one feature. No matching
STEP or new solid offset, face draft or batch Boolean form was found.

## House updates and Partdown 2 documentation

Accessed 26 December 2026 UTC. [House-3d](https://github.com/123avihai-collab/House-3d/tree/4e681857f5df124754d744b80a2679aff68448e7)
at 4e681857f5df124754d744b80a2679aff68448e7 (26 December 2026, 08:19:50 UTC)
had 699 Partdown paths against 617 at [13a70e0b](https://github.com/123avihai-collab/House-3d/tree/13a70e0ba16016213d6ffe520227f8871219bc84).
No root or applicable design licence identified. Read only. No source
was retained. The [109 added or changed paths](house-update.csv) in
the carport and TV wall designs all declare Partdown 3. The register
lists Git blob IDs and distinct call names after excluding strings
and line comments. The only review hits for loft, sweep, spline,
conic, shell, draft, offset, batch Boolean and specialised finish forms
were two [loft lines](https://github.com/123avihai-collab/House-3d/blob/4e681857f5df124754d744b80a2679aff68448e7/tools/design/carport-3d/site_bin.part.txt#L11-L13).
The tree has no STEP paths. No new language semantics follow.

The [PartUp Partdown 2 reference](https://github.com/pzfreo/partup/tree/0a1f052f945d418617dedd8c8f710c7f2c1bbae5/docs/guide/partdown-2/reference)
at 0a1f052f945d418617dedd8c8f710c7f2c1bbae5 (26 December 2026,
11:58:45 UTC, Apache-2.0) matched [0.2.7](https://github.com/pzfreo/partup/tree/bfd49f5ea9fd4b231e33618274abbf58b44f2207/docs/guide/partdown-2/reference)
on features, imports, expressions, index, finishes, drilling, surfaces,
profiles, paths and sweeps. The [box union review](../../../pilots/v027/translated/README.md)
uses the existing list of world displacements in the features guide.

[Additional NIRVANA Partdown 2 pairs](phoenix/README.md) were checked separately from the search counts above.
