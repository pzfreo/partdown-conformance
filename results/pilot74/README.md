# Positional edge selections on joined solids

> Historical diagnosis. See the [boundary measurement retests](../../pilots/residual/README.md) for the later passes.

Rounds 73 and 74 use the first, middle and last sorted IDs in each
of three families before expanding. The same point on the current
solid selects the edge even if it crosses an earlier round or changes
convexity. The [selector audit](../../tests/selectors.rs) checks that
the actual commands preserve coordinates, multiplicity and sizes.

Round 73 passed all 22 cases including the expansion. Round 74 passed
all nine pilots and 13 of the 17 additional cases at 1e-7. The four
[timeouts](../round74/outcomes.csv) were volume measurements after
successful STEP export. Each reached the 60-second limit. All 44 and
52 primary programs respectively matched their recorded inputs.

After the first measurement timeout, the previous worker reused local
case indices. For the 17 expansion cases each folder matched a unique
pair of checked-in base and step-01 files at calls 0003 and 0004. The
recovered archive uses this identity and the original order.ids. Its
configuration was identical across all five workers. The harness now
continues indices after restarts and rejects duplicate indices or
configuration changes on replay.

~~~sh
target/release/partdown-corpus run results/pilot74/selection.ids target/p74 --normals --closest --screw
target/release/partdown-corpus run results/round74/selection.ids target/r74 --normals --closest --screw
target/release/partdown-corpus second-opinion target/r74 target/check74
~~~

[Both marks](../round74/comparison.json) report timeout in all four
cases. OCCT replay timed out during the fillet call, which remeasures
the saved export. The 12 completed measurement pairs have matching
hashes. The four unfinished final exports also matched byte for byte
between archives. There is no final volume comparison for these calls.
No measuring fault or compiler defect is inferred.

[Isolated measurements](../reader-stages.md) now reproduce all four
mass timeouts independently on each reader after loading the saved STEP.
