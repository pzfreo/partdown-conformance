# Additional direct operations on PartUp 0.2.2

These attempts are separate from the [0.2.1 baseline](../README.md)
and the [release recheck](../../../diagnostics/release022/README.md).
The [inventory](coverage.csv) records explicit retries by source
manifest. A retry never earns a second ID. Across releases 1,359 of
1,386 distinct IDs have a strict direct version. All missing calls
for the five original operation names have a trial. There are 24
failures and three permitted refusals.

| Manifest | Pilot | Expansion | Qualified group |
| --- | ---: | ---: | --- |
| [Boundaries](boundaries.csv) | [4/9](boundaries/pilot/outcomes.csv) | [4/4](boundaries/expand/outcomes.csv) | Shell openings |
| [Meridians](meridians.csv) | [5/9](meridians/pilot/outcomes.csv) | [1/1](meridians/expand/outcomes.csv) | Vanishing roots |
| [Limits](limits.csv) | [5/9](limits/pilot/outcomes.csv) | [6/6](limits/expand/outcomes.csv) | Sequential turned fillets |
| [Relief](relief.csv) | [4/9](relief/pilot/outcomes.csv) | [5/5](relief/expand/outcomes.csv) | Drafted pockets |
| [Components](components022.csv) | [6/9](components022/pilot/outcomes.csv) | — | Turned chamfers, no remaining members |

Both spheroidal caps and the threaded rod passed with actual chamfers.
The thread uses the helical cut from round 43. The tight chain, snap fit
and flanged tube passed as well. The crease left 304 point queries
unanswered, the consumed end had an ambiguous classification and the
spindle disagreed at nine sample points.

All eight drafted-pocket programs cut the two overlapping strips and
four conical corners before applying the floor fillet at the original
witness. For turned grooves, rotating both radial frame axes by 90°
preserves the full turn while moving its seam. One passed and two
retained B15 failures. The three zero-size edits use a literal 0.0
at the original edge. Both runs returned B18 permitted refusals.
The audit records these only for zero-size edits. They contribute
neither strict passes nor expansion eligibility.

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
