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
