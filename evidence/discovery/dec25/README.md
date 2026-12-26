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
  The original controls (archive `842f41482:diagnostics/edge-addition/issue.md`)
  reproduce [PartUp #16](https://github.com/pzfreo/partup/issues/16).
  Six leaning-wall post and hole inputs each supply three points in
  one fillet call. The parser blocks this route. A future check must
  still verify the intended three edges and the simultaneous treatment.
* [Face plate](https://github.com/starbucks005-alt/etl-lab/blob/0dfba3935868e6745859b5e3118919f703664e51/al-panel/3D_printer_files/scripts/copper_v4/face_plate.part.txt#L11-L29)
  shows a grid of measured triples used with skin and thickness.
  The flat control (archive `842f41482:diagnostics/skin-grid/issue.md`) reproduces
  [PartUp #17](https://github.com/pzfreo/partup/issues/17).
  The 40 plain slab cases need a specified bicubic height field. The example leaves
  open whether the grid represents samples or control points and how
  thickness is applied. See the [subsequent assessment](../../operation-gaps.md).
* The new spline calls still lack a degree and knot vector. All 60
  spline-prism inputs have degree three and uniformly spaced knots.
  In an original black-box probe (archive `842f41482:diagnostics/spline-path/curve.part`)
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

## 08:31 UTC refresh

Rechecked all 49 default branches by commit and tree. Three advanced
([kelva-bms](https://github.com/jscott3201/kelva-bms/commit/b6cf6e6cf720ee6a7a229fa59b0dde67495eb49a),
[newship](https://github.com/pronoiaque/newship/commit/e70384224c571ffa59c7619d71e3a85d0c266427),
[gothenburg-3d](https://github.com/vadi2/gothenburg-3d/commit/4c1af55cb99d195ff338bd909361a34a31df7400ab1026faf68b705b2f9842e6)).
No added or modified matching design or STEP files. A 25 December
commit search for Partdown, versioned spellings, Claude 3D Builds,
part.txt with STEP, asm.txt with CAD and 3D Builds with STEP also found
four other leads. The default trees of christoyaz/cousj, ZZJ1617/ai-tools-nav,
dvsmir/ai-map and virtuoseweb/waimia-web contained no matching paths.
No further material entered the evidence register.

## Additional public designs and two matching exports

A wider metadata search for Partdown with STEP, CAD, 3D and fillet,
plus the versioned spelling, found nine additional repositories.
Four contained [28 Partdown 2 paths and two same-stem STEP files](additional.csv).
The ledger links to immutable revisions and records UTC dates, root
licences and SHA-256 hashes. The HeliosCAD and Aetheris pedestal
texts are byte-identical. Only the Aetheris pairs are used below.
The spline, chamfer and loft keyword follow-ups hit a search limit.
The survey covers a sample of GitHub.

At [Aetheris 561a8be](https://github.com/yuechen-li-dev/Aetheris/tree/561a8be893f2f2ab2d06df32d7c726bacc28d845)
on 2026-12-25 UTC, GNU AGPL v3 at repository root, the two designs
differ by one line, the 9 mm outer round. Both STEP headers identify
ShapeKit. Both files were published with the texts.

* [Pedestal source](https://github.com/yuechen-li-dev/Aetheris/blob/561a8be893f2f2ab2d06df32d7c726bacc28d845/fixtures/Canonical/DeclaredParts/parts/pedestal.part#L27-L28)
  selects the top of the base and sides of the boss with a concavity
  filter. [STEP #120](https://github.com/yuechen-li-dev/Aetheris/blob/561a8be893f2f2ab2d06df32d7c726bacc28d845/fixtures/Canonical/DeclaredParts/parts/pedestal.step#L124-L126)
  gives a torus of radii 26 and 4 at z = 16. A 4 mm foot on the
  radius 22 wall and the z = 12 deck gives exactly those dimensions.
  The top chamfer has a 45° conical support #114 at z = 40, radius 21.
* [Additional fillet](https://github.com/yuechen-li-dev/Aetheris/blob/561a8be893f2f2ab2d06df32d7c726bacc28d845/Aetheris.Partdown.Tests/data/pedestal-fillet9.part#L27-L29)
  names the base top and sides. The [published STEP](https://github.com/yuechen-li-dev/Aetheris/blob/561a8be893f2f2ab2d06df32d7c726bacc28d845/Aetheris.Partdown.Tests/data/pedestal-fillet9.step)
  retains the root torus #168 and adds radius 9 cylinders with
  centre lines at z = 3 and x = ±41 or y = ±21. Their positions
  agree with the 100 × 60 × 12 plate. At y = 21 the deck contact
  reaches the foot at |x| = √(26² − 21²) ≈ 15.32971. This matches
  the ends of the two degree (8,2) transition surfaces #269 and #330.
  The exports establish a specific interacting round. Their trimmed
  supports do not establish a general law for corner patches.

[PartUp #24](https://github.com/pzfreo/partup/issues/24) records the
original named-face control (archive `842f41482:diagnostics/named-root/issue.md`).
The paired-feature spelling builds. No Springcraft win follows from
these examples alone.

Retrying the three rate-limited public commit searches on 25 December
returned no chamfer or loft hits and one spline lead. The complete
[NodeCraft tree](https://github.com/TeamNodeCraft/NodeCraft/tree/ba7131be6a034bd158aff6aefd490283eaeef136)
at ba7131be6a034bd158aff6aefd490283eaeef136 (22 December 2026 UTC,
MIT and Apache licence files at root) has only samples/rust-export.step
and no matching Partdown design. No language inference follows.

## README search and verified through-cut chamfers

A public README search for Partdown or Claude 3D Builds on 25 December
2026 UTC led to ten additional hardware trees. The [retained register](readme-search.csv)
contains 173 Partdown 2 paths (including 11 assemblies), 206 Partdown 3
paths and 34 STEP paths from four repositories. Each row links to the
commit and records its UTC date, root licence observation and verified
Git blob ID. The counts describe newly surveyed paths, without asserting
that each file was created overnight or originated independently.
Two unrelated .part files were discarded. The [Rasad snapshot](https://github.com/R1th1shwork/rasad/tree/73d8c74938e9ada2c4b395db59a74647a5d89f83)
(25 December 2026 UTC, all rights reserved) is excluded from this register
and all inferences because its licence restricts reuse.

The following designs and ShapeKit STEP files are from
[open-robot-designs](https://github.com/drishyabashyal/open-robot-designs/tree/2bd940d352dc0a442acb827d54329cc4afcdb821),
2bd940d352dc0a442acb827d54329cc4afcdb821, 25 December 2026 UTC, MIT.

* [Tray](https://github.com/drishyabashyal/open-robot-designs/blob/2bd940d352dc0a442acb827d54329cc4afcdb821/battery-tray-6in-hull/source/tray.part#L122-L135)
  selects through-cut walls and the floor extrusion together. For eight
  rounded rectangular slots, four corner arcs each and two mouths predict
  64 conical supports. The [export](https://github.com/drishyabashyal/open-robot-designs/blob/2bd940d352dc0a442acb827d54329cc4afcdb821/battery-tray-6in-hull/step/tray.step)
  contains 32 opening down at z = −43.2 and 28 opening up at −39.8
  with reference radius 2. Four opening up use the equivalent radius
  2.8 at −39. All half angles are π/4. The floor spans −44 to −39.
  Thus the bevel removes 0.8 at both ends. [PartUp #25](https://github.com/pzfreo/partup/issues/25)
  has an independent circular control (archive `842f41482:diagnostics/bore-mouths/issue.md`).
* [Wire cover](https://github.com/drishyabashyal/open-robot-designs/blob/2bd940d352dc0a442acb827d54329cc4afcdb821/rail-wire-clip/source/cover.part#L10-L33)
  adds two near-edge selections. At wire diameter 6.1, centre spacing
  is 7.6 and the roof height is 6.95. The inside radius 0.5 places its
  axes at z = 6.45 and |y| = max(5,4.7 + 3.8(n−1)) − 0.4.
  For [one](https://github.com/drishyabashyal/open-robot-designs/blob/2bd940d352dc0a442acb827d54329cc4afcdb821/rail-wire-clip/step/cover_one.step#L134-L139),
  [two](https://github.com/drishyabashyal/open-robot-designs/blob/2bd940d352dc0a442acb827d54329cc4afcdb821/rail-wire-clip/step/cover_two.step#L134-L139)
  and [three](https://github.com/drishyabashyal/open-robot-designs/blob/2bd940d352dc0a442acb827d54329cc4afcdb821/rail-wire-clip/step/cover_three.step#L134-L139)
  wires, cylinders #130 and #133 match ±4.6, ±8.1 and ±11.9 respectively.
  This strengthens the geometry evidence for PartUp #16.
* [Battery](https://github.com/drishyabashyal/open-robot-designs/blob/2bd940d352dc0a442acb827d54329cc4afcdb821/battery-tray-6in-hull/source/battery.part#L7-L9)
  adds cap faces inside one selection. The original control (archive `842f41482:diagnostics/bore-mouths/ends.part`)
  on 0.2.0 exports two tori with major radius 8 − 2 = 6 and minor
  radius 2. This tests a different operation from adding edge groups.

[Snowdrift](https://github.com/jonjin/christmas-tree-2026-h2d/blob/81a266cecc50bf2cb956a06935ede7cf98df114b/relief-tree/design/snowdrift.part.txt)
at 81a266cecc50bf2cb956a06935ede7cf98df114b, 25 December 2026 UTC,
no root licence found, uses a spline point list. There is no matching
STEP or definition of the knot vector, degree or endpoint conditions.
The retained Partdown 2 texts provide no new exact spline or skin law.

### Follow-up at 09:42 UTC

A public GitHub commit search for Partdown since 08:10 UTC surfaced
[Aetheris](https://github.com/yuechen-li-dev/Aetheris/tree/135c4bf3fb190e621ade01b2d7b80740d2574a5c)
(25 December 2026, 09:22 UTC, AGPL-3.0) and
[HeliosCAD](https://github.com/yuechen-li-dev/HeliosCAD/tree/72e60f0781c4834a69e3883039f16370041ad26b)
(25 December 2026, 09:11 UTC, AGPL-3.0). A filename-only screen
found three and two pedestal files respectively. These are kernel
or CAD project fixtures with no independent provenance established
in this screen. No implementation or comparison data was used and
no new language behaviour inferred. These leads are outside the
49-repository sample.

### Follow-up at 10:15 UTC

No further public commit hits for Partdown or "part.txt" since 09:42 UTC
in the searches so far. Re-examining existing public designs proved useful.
The [valve body](https://github.com/TurkisiEngineering/turkisi-cad-hub/blob/a292d275be81e9630649d639d7385da89f8040e5/yayinlar/2026-12-22-p26-igne-valf/kaynak/valve_body.part.txt#L67-L71)
at a292d275be81e9630649d639d7385da89f8040e5, 24 December 2026 19:29 UTC,
no detected root licence, uses a Partdown tool with an origin on the
imported cut. See five independent mathematical controls (archive `842f41482:diagnostics/attached-cutter`)
for its inverse frame convention and round 73 (archive `842f41482:observed/families/coverage/README.md`)
for applications to placed helices and lofts. The six leaning-wall cases
above also have an independent construction in round 71. The grouped
selection parser issue can still be tested in isolation.

### Follow-up at 10:32 UTC

The later search for Claude 3D and 3D Builds surfaced one additional
[public design folder](https://github.com/hardikk-gupta/Be-Someone-s-Santa/tree/18e438da4488e3b200bfc676061e786beb2cb5dc/imported/3d-builds-design)
at 18e438da4488e3b200bfc676061e786beb2cb5dc, 25 December 2026 at
09:56 UTC, no root licence detected. Checked 105 file headers against
the Git blobs at that revision. All 104 part files and one assembly
declare version 3. No STEP or STP path at that revision. This is
outside the original 49-repository sample.

#### Partial revolution direction

[Outside corner](https://github.com/Eric-Ness/fingerboard-pool-bowl/blob/a6f334b390e0fb6f7af46fa6918b45239ee2be49/source/hip.part#L68-L72),
[quarter parameters](https://github.com/Eric-Ness/fingerboard-pool-bowl/blob/a6f334b390e0fb6f7af46fa6918b45239ee2be49/source/quarter.part#L11-L15)
and the published [outside-corner STEP](https://github.com/Eric-Ness/fingerboard-pool-bowl/blob/a6f334b390e0fb6f7af46fa6918b45239ee2be49/step/outside-corner.step)
are all at a6f334b390e0fb6f7af46fa6918b45239ee2be49, 23 December 2026
at 14:36 UTC, CC0-1.0. STEP SHA-256
`ad6115dd19489c1ace9a90094aade4cb4a4970b0c6b5afff314aec9c392d0e73`.

The public design's coping is a circle of radius 4 on XZ at
(54 − 2.83, 80 + 1.2 − 4), followed by a positive 90° turn about
local y. STEP #2025 is the torus with radii 51.17 and 4 at z=77.2.
The two ends have centres (51.17,0,77.2) and (0,−51.17,77.2)
at #2776 and #4447, consistent with the floor in the fourth quadrant.
This ties the file to the operation and establishes the sign in this
example. The independent sector probe (archive `842f41482:diagnostics/axis-parabola/quarter-turn.part`)
on PartUp 0.2.0 turns towards positive Y (end radius 6 at #139).
This is already tracked in [PartUp #36](https://github.com/pzfreo/partup/issues/36).
Keep placed-frame sign assumptions separate from this XZ observation.

The symmetric control (archive `842f41482:diagnostics/axis-parabola/symmetric.part`)
places two opposite 45° sectors about their common bisector. The
meridian is unchanged by reflection in z, so reversing both sweep
directions exchanges the two sectors. The total is one quarter of
the full parabolic volume (archive `842f41482:diagnostics/axis-parabola/issue.md`),
36π/5 mm³. The pinned reader measured 22.619467105846507 mm³.

### Recheck at 11:00 UTC

Checked 54 public repository leads again, including the four additional
repositories from README searches and the Santa design. Of 53 accessible
repositories, eight had moved since the previous check. Comparing Git
tree paths and blob IDs in these revisions found no added, removed or
changed .part, .asm, .part.txt, .asm.txt, STEP or STP path. GitHub returned
404 for simonfelding/workshop, including a second repository metadata
request. The earlier file register is a historical observation.
Public commit search for Partdown, 3D Builds and part.txt since
10:25 UTC produced no additional design lead.

A more useful finding came from screening existing files for repeated
features. The additive and subtractive examples (archive `842f41482:diagnostics/spun-cut/issue.md`)
share a revision of Kelva, 67b47ba79d3826354558cd33c8363c63139efcbf,
24 December 2026 at 21:16 UTC. The [publisher's licensing statement](https://github.com/jscott3201/kelva-bms/blob/67b47ba79d3826354558cd33c8363c63139efcbf/README.md#licence)
specifies Apache-2.0 or MIT. This clarifies the abbreviated licence
label in the earlier candidate register. An independent additive
control gives the predicted volume for four oblique ellipse segments.
The subtractive control reproduces [PartUp #59](https://github.com/pzfreo/partup/issues/59).

### Search update at 11:27 UTC

The public repository search for Partdown in names, descriptions or
READMEs pushed since 11:00 UTC found a [switch drive](https://github.com/gupbeheer/brick-switch-remote/tree/75aff246aeafe856fd75da82354c0b3c80e6ce64/switch-drive)
by Gup Beheer B.V., revision 75aff246aeafe856fd75da82354c0b3c80e6ce64
of 25 December 2026 at 11:20 UTC. The [subdirectory licence](https://github.com/gupbeheer/brick-switch-remote/blob/75aff246aeafe856fd75da82354c0b3c80e6ce64/switch-drive/LICENSE)
is CC BY 4.0 for designs and exports. The base, slider and lid have
left and right STEP files alongside two assembly exports. The inspected
sources use Partdown 3. The lid combines selected sides for a chamfer
and names a concave root for a fillet. The bought gear has a backlash
argument and no separate STEP. None establishes these behaviours in
Partdown 2 or reproduces the Springcraft gear flank definition.

### Printer assemblies at 11:52 UTC

[Korvova/3dhend](https://github.com/Korvova/3dhend/tree/151a3f7f08b390934c5889973f333b077db05ba1)
at 151a3f7f08b390934c5889973f333b077db05ba1, 25 December 2026 at
11:45 UTC. No licence detected. The public tree contains 61 Partdown
2 parts and three version 2 assemblies in the first project. Its
108 version 3 files in the second project were screened separately.
No matching STEP or STP found. Use these as syntax leads only.

* [Shoulder pinion](https://github.com/Korvova/3dhend/blob/151a3f7f08b390934c5889973f333b077db05ba1/1-printer-sborshchik/project/shoulder_pinion.part.txt#L7)
  uses gear with module, turn and backlash. [Tube gear](https://github.com/Korvova/3dhend/blob/151a3f7f08b390934c5889973f333b077db05ba1/1-printer-sborshchik/project/tube_gear.part.txt#L9)
  subtracts a circle from the gear in the sketch. See the
  independent check (archive `842f41482:diagnostics/release021/README.md`).
* [Cabin](https://github.com/Korvova/3dhend/blob/151a3f7f08b390934c5889973f333b077db05ba1/1-printer-sborshchik/project/cabin.part.txt#L13-L15)
  shares one section between two lofts. This does not establish
  tangent continuity. [Car](https://github.com/Korvova/3dhend/blob/151a3f7f08b390934c5889973f333b077db05ba1/1-printer-sborshchik/project/car.part.txt#L9-L13)
  uses a fillet and a later pocket chamfer with named faces.
* Pressure angle on the vise gear and tube along a helix on the arm
  spring occur in version 3. Do not transfer those forms to version 2.

### Search update at 13:55 UTC

Public GitHub repositories mentioning Partdown and pushed since
11:52 UTC included [3dhend](https://github.com/Korvova/3dhend/tree/a36ad72538561dd8e18baebb1cbde884b3a95b4c)
(25 December 2026, 13:25 UTC, no licence detected, no modified or added design or STEP blobs relative to
151a3f7) and [Ender 3 MMX hub](https://github.com/pagarca/ender3-mmx-hub/tree/775f5274287a4852f92d4d4456d7429ff3d7e6e5)
(25 December 2026, 12:31 UTC, [CERN-OHL-S-2.0](https://github.com/pagarca/ender3-mmx-hub/blob/775f5274287a4852f92d4d4456d7429ff3d7e6e5/LICENSE)).
Verified the latter's 29 sources and ten STEP files against their Git
blob IDs. All source headers declare version 3.

The [guide bushing](https://github.com/pagarca/ender3-mmx-hub/blob/775f5274287a4852f92d4d4456d7429ff3d7e6e5/src/bushing.part.txt)
and [published STEP](https://github.com/pagarca/ender3-mmx-hub/blob/775f5274287a4852f92d4d4456d7429ff3d7e6e5/step/04-guide-bushing.step)
support equal axial and radial chamfer setbacks on an outside tip and
an inside mouth. Let F(a,b) = (a² + ab + b²)/3. With default dimensions
the volume divided by π is

    6.8 × 3.05² + 0.1 × 2.3² + 0.4 F(2.3,1.9)
    − 6.5 × 1.55² − 0.8 F(1.55,2.35).

The predicted volume and the published file read with
`original/examples/oval_mass.rs` agree at 147.19749118823515 mm³.
SHA-256 digests in source and STEP order are
`8e9ca775ce9475d2eb9087c61fb2793d609ce358f0e56b4483edd8d7f8d46645`
and `5e2b79b41710f0995e5d258ca8f5a1c38c815b40d74a4a974daa7fd1c06050b0`.
This adds no evidence for unequal setbacks or new Partdown 2 syntax.

### LPG scale follow-up

Accessed 25 December 2026 UTC, outside the original survey counts.
[boodskap/lpg-scale](https://github.com/boodskap/lpg-scale/tree/b8c4203dcff0615f2b957bcdcbe441945402e69c/hardware/source)
at `b8c4203dcff0615f2b957bcdcbe441945402e69c` carries an
[MIT licence](https://github.com/boodskap/lpg-scale/blob/b8c4203dcff0615f2b957bcdcbe441945402e69c/LICENSE).
All 17 parts and both assemblies declare Partdown 3. The
[main assembly](https://github.com/boodskap/lpg-scale/blob/b8c4203dcff0615f2b957bcdcbe441945402e69c/hardware/source/main.asm.txt)
and [published AP214 STEP](https://github.com/boodskap/lpg-scale/blob/b8c4203dcff0615f2b957bcdcbe441945402e69c/hardware/lpg_scale.step)
share the name LPG cylinder scale. The
[lid](https://github.com/boodskap/lpg-scale/blob/b8c4203dcff0615f2b957bcdcbe441945402e69c/hardware/source/lid.part.txt)
uses a single radius on two corners and a single chamfer distance
on a selection including the fillet. The assembly header alone cannot
verify individual setbacks. No variable radius or Partdown 2 rule follows.

### Public GitHub update at 16:11 UTC

Accessed 25 December 2026 UTC. A public repository search for
Partdown in the name, description or README, pushed after 15:37 UTC,
found the following changes. Counts are outside the original survey.
All 20 new or revised source files declare Partdown 3.

| Repository and commit | Changed sources | Published STEP | Licence |
|---|---:|---|---|
| [boodskap/lpg-scale](https://github.com/boodskap/lpg-scale/tree/24c8af78624060826e420c8cf1d096e9dc52bfec/hardware/source) · `24c8af78624060826e420c8cf1d096e9dc52bfec` | 3 | [Assembly](https://github.com/boodskap/lpg-scale/blob/24c8af78624060826e420c8cf1d096e9dc52bfec/hardware/lpg_scale.step) | [MIT](https://github.com/boodskap/lpg-scale/blob/24c8af78624060826e420c8cf1d096e9dc52bfec/LICENSE) |
| [devidodu55/labrax-matx](https://github.com/devidodu55/labrax-matx/tree/65653046b0eefecb6ad725514e1fe08a4fb4a7c2/sources) · `65653046b0eefecb6ad725514e1fe08a4fb4a7c2` | 11 | [Six files](https://github.com/devidodu55/labrax-matx/tree/65653046b0eefecb6ad725514e1fe08a4fb4a7c2/step) | No root licence detected |
| [Icoolhed/iphone-panel](https://github.com/Icoolhed/iphone-panel/tree/c28f01846d044c44c7be42a75b4d63b8bd644967/stand/model) · `c28f01846d044c44c7be42a75b4d63b8bd644967` | 6 | None found | No root licence detected |

The six Labrax STEP headers all name body.step. The names alone
cannot establish the source-to-export mapping. The scale's hub and
arm still use single-size edge treatments. No Partdown 2 rule or
geometry credit follows from this search.

### Public robot designs

Checked 2026-12-25 UTC. The [inventory](robot-designs.csv) records
each link, commit, date and licence search. No licence was found
for either project. No designs or third-party STEP data are included.
These are additional sources outside the earlier search totals.

[Robot arm](https://github.com/giovo90/ramie-robotyczne/tree/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad)
has 69 Partdown 2 parts, one version 2 assembly and 44 STEP exports
including the assembly. Individual observations and original controls
are linked below. The geometry checks concern the specified features
only. The public snapshot alone cannot prove every export was generated
from the adjacent text at the same time.

| Public feature | Independent check | PartUp |
|---|---|---|
| M4 and M5 holes (archive `842f41482:diagnostics/thread-hole/README.md`) | Five designs, 32 bore cylinders, end circles and thread labels | [#44](https://github.com/pzfreo/partup/issues/44#issuecomment-8071163880) |
| Recessed frame (archive `842f41482:diagnostics/placed-hole/README.md`) | Entry through both walls of a channel | [#73](https://github.com/pzfreo/partup/issues/73) |
| Circular edge filter (archive `842f41482:diagnostics/circular-rims/README.md`) | All four rims on each of three shaft variants | [#74](https://github.com/pzfreo/partup/issues/74) |
| Unary rounding (archive `842f41482:diagnostics/arm-syntax/README.md`) | Syntax only, no tie convention | [#75](https://github.com/pzfreo/partup/issues/75) |
| Indexed side (archive `842f41482:diagnostics/arm-syntax/README.md`) | Syntax only, side numbering remains unresolved | [#32](https://github.com/pzfreo/partup/issues/32#issuecomment-8071235229) |

The [illustrative gear](https://github.com/giovo90/ramie-robotyczne/blob/d5a87fb2e9820a6a2c9b1975ad90bbbb026ec8b2/cad/model/wydruk.part.txt#L6)
uses a tooth count and module. It gives no profile equivalence to
Springcraft's explicit tooth curves. The [six gripper designs](https://github.com/moifort/loop/tree/2e300518d14785bd04f4c84252debf3bee964ad2/robot/3d-builds/pince/source/fiches)
import meshes without adjacent STL files. No mesh paths or geometric
semantics were inferred. Neither project supplies new control-net,
non-planar path, variable-radius or unequal bevel syntax. No
Partdown 3 header substitutions were used for conformance.

## Evening check, 2026-12-25 UTC

An additional public Partdown commit search found a [fountain
design](https://github.com/ookgezellig/arnhemsche-eau-de-cologne-fontein/tree/c795a14b1e5a0c063048bac72938d12b285205a0/ontwerp/partdown)
committed at 11:36:17 UTC. No root licence was found. All [78 headers](evening.csv)
read `partdown 3` and there was no STEP file in the recursive tree.
Excluded from Partdown 2 evidence. At the following three indexed
commits, all candidate design, STEP and root licence files matched
previously inventoried blobs. No additional language evidence was used.

* [Fission-180](https://github.com/Luca0422git/Fission-180/tree/eeba0709fd8ae4a20341f3f1c5a7f07f40ef556d)
* [T3LabLite](https://github.com/thanhtranarch/T3LabLite/tree/4cedd6bbf5b7fef405bda52efaf30f576c577dcf)
* [MJX Hypercar](https://github.com/captrambo/mjx-hypercar-printable-rc-car/tree/9785c97e8ed6e83224a22a7b94c3c7cc26b2616f)
