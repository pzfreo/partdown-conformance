# Boundary preservation in mixed selections

26 December 2026 UTC. The [nine pilots](record.json) and
[seven confirmations](confirm/record.json) used Partdown 2, the
[16b827ee PartUp 0.2.6 build](../main16b8/README.md#reproduce),
Quiddity 0.7.3 and the unchanged Springcraft 3.1.1 judge. The
selection deliberately omits --raw-profiles so ordinary sketch regions
and untranslatable boundary lists reach the same worker configuration.

| Inputs | Pilots | Confirmations | Current observation |
|---|---:|---:|---|
| Outside hole | 3 | 1 | Unsupported before compilation |
| Crossing curved loops | 3 | 3 | Unsupported before compilation |
| Touching circular hole | 3 | 3 | Pass at 1e-7 |

These are infrastructure checks. All sixteen retained their previous
marks. No new compiler issue or coverage gain follows.

## Infrastructure fault and fix

Before the change an 8 mm square starting at the origin with a clockwise
circle of radius 1 centred at (12,12) was written as a sketch difference
in normal mode. That difference discards the entire hole. The regression
test failed on the original formatter. The standalone inventory already
declined the raw requests and round 104 used the explicit raw mode.

The shared formatter now checks the proposed subtraction before writing
a sketch. It uses the enclosing limits supplied by Springcraft's
[profile bounds](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/profile.rs#L875-L913).
An inner full circle of radius r must have its centre between the
lower limit plus r and the upper limit minus r on both axes. Equality
allows tangency. Line and conic endpoints must lie inside or on those
limits. A conic pole need not lie there. The formatter does not edit
segments or decide validity. A failed translation earns no B18 credit.

This check catches all ten [outlying boundaries](../../evidence/discovery/dec26/arcs/README.md)
in the present corpus. It cannot establish containment in general.
For example a hole can cross a concave outline while staying inside its
bounding box. Keep --raw-profiles when the request requires an ordered
boundary list. That mode still declines every multi-loop extrusion and
revolution before subtraction.

The initial pilot stopped two ellipse cases at conic formatting.
Moving the boundary check before formatting aligned the reasons with
the standalone inventory. The linked pilot report is the repeat using
the final order. All ten unsupported requests recorded only a translation
diagnostic for their sole call. There was no STEP to measure.

## Tangent controls

All six [touching holes](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/limits.rs#L598-L625)
have a square of side s = 4r and a circle centred at (x+r,s/2), where
x is the left edge. Extrusion by h gives h(s²−πr²). A revolution by
angle θ in radians gives θ[s²(x+s/2)−πr²(x+r)] by the first moment
of area. The [measurements](measurements.csv) agree within 5.46e-12 mm³.
All 48 standalone sources matched actual PartUp inputs.

## Reproduce

From the repository root set PARTUP to the pinned executable. Use Node
24.22.3 for the independent recording check.

~~~sh
set -eu
cargo test --locked --release --lib
cargo build --locked --release --bins
d=pilots/profile-guard
w=$(mktemp -d)
cli=target/release/partdown-corpus
"$cli" check-inputs suite
"$cli" run "$d/selection.ids" "$w/nine" --cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference
"$cli" run "$d/confirm/selection.ids" "$w/confirm" --cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference
node "$d/check.mjs" "$w" | cmp - "$d/measurements.csv"
~~~

## Replaying the mixed selection

On 26 December 2026 UTC the runner rejected an attempt to add
`--raw-profiles` to the ordinary nine-case recording before creating an
output directory. Replaying with matching options reproduced all nine
verdicts, reasons and check records. The 48 Partdown inputs, three
STEP inputs, 48 STEP exports and six unsupported diagnostics were
byte-identical. Timing fields outside the check records vary.

The profile setting is absent from the judge's capability list.
The [shared recording reader](../../src/recording.rs) checks the
worker metadata instead. Ordinary mode omits the marker. Raw mode
writes it once. The [CLI regression](../../tests/cli.rs) exercises
both directions of mismatch, including when calibration alone agrees
with the requested mode. The OCCT path inherits the recorded mode.

Run the following in Bash after the commands above, keeping the same
working directory and variables. The byte comparison below assumes one
uninterrupted worker per case session, as observed for these pilots.

~~~bash
set -euo pipefail
flags=(--cylinder --normals --closest --curvature --step-input --screw --sweep --sweep-path --drawings --interference)
if "$cli" run "$d/selection.ids" "$w/mismatch" --replay "$w/nine" \
    "${flags[@]}" --raw-profiles 2>"$w/mismatch.log"
then
    exit 1
fi
grep -F 'calibration: replay setting for --raw-profiles differs' "$w/mismatch.log"
test ! -e "$w/mismatch"
"$cli" run "$d/selection.ids" "$w/replayed" --replay "$w/nine" "${flags[@]}"
for stage in nine replayed
do
    jq -S '.cases|map({id,result,outcome,why,checks})' "$w/$stage/report.json" >"$w/$stage.checks"
    (
        cd "$w/$stage/session-1/"*/
        find . -type f \( -name input.part -o -name input.step -o -name output.step \
            -o -name unsupported.txt \) -print0 | sort -z | xargs -0 sha256sum
    ) >"$w/$stage.sha"
done
cmp "$w/nine.sha" "$w/replayed.sha"
cmp "$w/nine.checks" "$w/replayed.checks"
~~~
