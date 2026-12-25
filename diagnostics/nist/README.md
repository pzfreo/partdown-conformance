# Public AP242 triangle strips

The National Institute of Standards and Technology is the source of
[FTC08](https://www.nist.gov/document/nist-pmi-step-files). See the
[archive digest and licensing terms](../../upstream/nist/NOTICE).
The input was checked on 2026-12-25. It is a public benchmark input,
not a paired reference export. Reproduce after the upstream fetch with
`python3 -B diagnostics/nist/strips.py`.

For step-nist-521a271867ce2368 follow the single TESSELLATED_SOLID
to its 272 complex triangulated faces and common coordinate table.
Resolve local indices before alternating winding along each strip.
Twenty repeated-index triples have zero area. Their positions still
count for strip parity. The separate tessellated annotation shell
is not a member of this solid.

All 1,636 points occur. Each of 5,052 edges occurs once each way,
each vertex link forms a single cycle and the mesh is connected.
With 3,368 triangles the Euler characteristic is −48. This checks
combinatorial closure only. It does not test self-intersection.

The [PartUp import guide](../../evidence/discovery/partup-reference.md)
describes binary STL. Every coordinate recovers its six decimal places
on rounding back from binary32, but the largest displacement is
0.000000805 mm. Summing half cross-product norms and oriented tetrahedra
gives area 191437.912243645 mm² and volume 503280.819870153 mm³ from
the STEP text. Binary32 gives 191437.912079526 and 503280.797646272.
This is a possible mesh transport for a future validity pilot. Verify
the exported triangulation before giving any credit. Native STEP input
remains [PartUp #80](https://github.com/pzfreo/partup/issues/80).
No compiler or benchmark was run for this inventory.

## Plate check

The three public NIST 09 inputs came from the same pinned archive.
Run `python3 -B diagnostics/nist/plate_mass.py` after the upstream fetch.
This calculation shares the STEP loop reader with the adapter. It
integrates the boundaries independently of Partdown construction and
does not read the judge's expected values.

Each circular segment adds signed area r²(θ−sin θ)/2 to the chord
polygon. Extruding the lower net area A with total perimeter P through
height h gives volume Ah and area 2A+Ph. For each blind recess subtract
its area times depth and add its perimeter times depth to the area.
Opening a cylindrical bore of radius r to radius R at 45° removes an
additional π(R−r)²(R+2r)/3. Replace its cylindrical strip and planar
annulus with the frustum lateral area π(R+r)√2(R−r).

| Source | Integral volume mm³ | Integral area mm² |
| --- | ---: | ---: |
| AP203 FTC09 | 136445.104825 | 96614.233801 |
| AP242 FTC09 | 136445.105230 | 96614.234052 |
| AP242 STC09 | 136445.104792 | 96614.233842 |

All three standalone PartUp 0.2.4 exports measured within 2 × 10⁻⁹
of the respective unrounded values using the original oval_mass
example. The [STC09 metadata](../../upstream/nist/validation.json)
reports 136465.160887 and 96625.815363. These differ from the boundary
integrals by about 0.015% and 0.012%. The original judge reports agreement
at 0.1% for information and scores only reading and geometric validity.
No metadata or tolerances changed.

## Verified strip transport on PartUp 0.2.4

The National Institute of Standards and Technology is the source of
the mesh in [the FTC08 pilot](../../observed/exchange/strips/pilot/cases/step-nist-521a271867ce2368).
See [NOTICE](../../upstream/nist/NOTICE) for terms. This derived STL
contains the oriented nondegenerate triangles from the tessellated
solid. The Partdown program uses a content-addressed Base64 sibling.
A binary file of the same stem would shadow that sibling and is rejected.

With the upstream files installed, run from the repository root

```sh
case_dir=observed/exchange/strips/pilot/cases/step-nist-521a271867ce2368
"$PARTUP" build "$case_dir/01-read.part" -o target/strip-export.step
python3 -B diagnostics/nist/check_mesh.py target/strip-export.step
python3 -B observed/exchange/check.py observed/exchange/strips audit strips
```

The 1,636 binary32 positions and 3,368 oriented triangles match exactly,
including multiplicities. Cyclic vertex rotations preserve winding.
STL is a lossy coordinate transport as quantified above. Every position
rounds back to the six printed decimals. Only Q1/Q2 are scored. The
other two FTC08 inputs contain analytic faces and cannot use this route.
CTC02 has 28–34 spline faces per file, and the 07 inputs each have 20.
All eight analytic pilots remain unsupported. No expansion qualified.

## Remaining solid inputs

[Support inventory](surfaces.csv) counts ADVANCED_FACE references
including complex rational surfaces. Regenerate with
`python3 -B diagnostics/nist/surfaces.py`. Cylinder direction counts
group opposite unit directions after rounding to eight places for
triage only. They do not imply distinct drilling operations. CTC03
is the smallest common family with planes and cylinders alone.
