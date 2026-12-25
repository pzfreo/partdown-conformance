# Additional direct operations on UpPart 0.2.2

These attempts are separate from the [0.2.1 baseline](../README.md)
and the [release recheck](../../../diagnostics/release022/README.md).
The [inventory](coverage.csv) records explicit retries by source
manifest. A retry never earns a second ID. Across releases 1,344 of
1,364 distinct IDs have a strict direct version. There are 22 IDs
with at least one missing command still untried.

| Manifest | Pilot | Expansion | Qualified group |
| --- | ---: | ---: | --- |
| [Boundaries](boundaries.csv) | [4/9](boundaries/pilot/outcomes.csv) | [4/4](boundaries/expand/outcomes.csv) | Shell openings |
| [Meridians](meridians.csv) | [5/9](meridians/pilot/outcomes.csv) | [1/1](meridians/expand/outcomes.csv) | Vanishing roots |
| [Limits](limits.csv) | [5/9](limits/pilot/outcomes.csv) | [6/6](limits/expand/outcomes.csv) | Sequential turned fillets |

The nine remaining turned profiles passed with both original fillet
calls in order. The second call uses its own witness on the edited
stock. For each limiting family, one of three passed. The other four
reported ambiguous classifications, so no limiting family expanded.

All seven shell openings passed. For adjacent top and right openings
extend the box to width w + 2t, shell from the top and cut it back to
width w. The cavity extends to w + t so the entire right wall has gone.
Opposite openings and perforated profiles retain the original selectors.
Turning a rectangular meridian and using a single arc outline for rounded
prisms left five ambiguous B15 results near fillet limits.

All four disappearing roots passed with the tangent construction
[proved here](../README.md#what-each-program-exercises). Reflecting the
offset disk and its half-plane about the rotation axis preserves the
spindle. Two B15 disagreements remain on spindles and two inside-corner
shells have ambiguous point classifications. No failed triple expanded.

Run from the repository root with the pinned 0.2.2 executable.
Substitute the desired manifest name for boundaries for other rounds.

~~~sh
python3 -B observed/direct/releases.py >target/coverage022.csv
cmp target/coverage022.csv observed/direct/v022/coverage.csv
work=$(mktemp -d)
for phase in pilot expand; do
  python3 -B observed/direct/check.py v022/boundaries "$phase"
  python3 -B observed/direct/exercise.py observed/direct/v022/boundaries.csv "$work" "$phase"
done
~~~
