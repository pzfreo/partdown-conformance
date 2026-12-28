# Finite cylinder batches in Partdown 2

26 December 2026 UTC. **Opt-in diagnostic only.** The normal suite,
the frozen report and the 1,395-ID ledger retain the original verdicts.
These are 33 candidates for review under Springcraft's one-call rule.
The [nine pilots](pilot.ids) cover three sizes each with positive,
nominally zero and negative web widths. The [other 24](remaining.ids)
complete the translated cylinder requests, including four additional
400-tool patterns. [Input audit](../../evidence/discovery/syntax-audit/batch-inputs.csv).

## What the one call does

[Springcraft](../../upstream/suite/src/run.rs#L3996-L4097) constructs
the target and every tool independently. When the experimental worker
receives difference_all, it checks that every supplied tool handle is
the unchanged result of a native cylinder constructor. A Boolean result
or imported shape cannot be substituted. The tools must share the
positive world Z direction, start elevation, finite height and radius.
The target is Springcraft's extrusion stand-in for the supplied box.

The [drilling reference](https://github.com/pzfreo/partup/blob/0a1f052f945d418617dedd8c8f710c7f2c1bbae5/docs/guide/partdown-2/reference/drilling.md)
(PartUp, Apache-2.0, committed and checked 26 December 2026 UTC)
documents point lists, framed drills, diameter and finite depth.
For the common start z₀, the entry frame has origin (0,0,z₀) and
axes (+X,−Y,−Z). Local (x,−y) therefore names the original (x,y,z₀).
Drilling along negative frame Z advances in world +Z. Diameter 2r
and depth h express the full finite cylinder. The ordered list keeps
every centre coordinate, including rounding in nominal tangencies.
One hole call consumes that list. There is no intermediate sketch
union, pattern inference, repeat or sequential subtraction in this program.
The [separate binary programs](each) follow the judge's second request
with native tube solids and difference calls in order.

**Review question for Springcraft.** Does a single native batch cut
accepting the exact finite cylinder parameters of all the supplied
solid handles qualify as difference_all on that restricted domain?
The [earlier audit](../../evidence/discovery/syntax-audit/constructors-and-batches.md)
requires separate tools. This call supplies them parametrically, without
referencing each solid by name in the final expression. Count no new
conformance credit pending that interpretation. No general support for
arbitrary tool solids follows.

## Independent checks

[Original control](control.part) starts two radius-one drills at z=−1
and travels 3 mm into a 12 × 8 × 5 mm box starting at zero. The removed
cylinders have height 2 and centroid z=1. Volume is 480−4π and surface
area is 392+8π. [Quiddity](control.csv) also confirms the centroid in
all three coordinates, including the sign of local Y.

The [pilot](pilot.csv) and [expansion](remaining.csv) are direct PartUp
1ce74656 builds and Quiddity 0.7.3 measurements of the batch only.
The initial build used the final binding name bores. The worker's
equivalent binding is solid1. All other source bytes agree.
All 33 outputs are valid and resolved. Volumes and areas agree with
Springcraft's closed forms to within 1e−10 mm³ and 1.5e−10 mm².
Separated tools leave one component. At contact or overlap, each cell
of the grid encloses a separate island of stock. The expected number
of components is 1+(nx−1)(ny−1), including the outside frame.
[Offline checks](check.mjs) compare all 2,919 tool addresses to the
binary programs. These measurements alone cannot earn a B28 pass.

## Reproduction

Run `node pilots/batch-drill/check.mjs` for the offline audit.
For source regeneration use an empty directory and the pinned upstream.
The archived binary programs use the historical difference extension.
New ordered programs import one native tube per cut from ID-prefixed
siblings. Compare the one-call files byte for byte and audit the new
ordered bundles separately. Both remain excluded from scoring.
The diagnostic worker remains disabled by default.

~~~bash
set -eu
d=pilots/batch-drill
w=$(mktemp -d)
cargo build --release --locked --bins --example batch_drill
cat "$d/pilot.ids" "$d/remaining.ids" > "$w/all.ids"
target/release/examples/batch_drill "$w/all.ids" "$w"
while read -r id
do
  cmp "$w/$id.part" "$d/$id.part"
done < "$w/all.ids"
python3 results/public_syntax.py check "$w/each"
DRILL_ORDERED_DIR="$w/each" node "$d/check.mjs"
~~~

For a fresh diagnostic selection use the following command with IDS
pointing to the selected case list, PARTUP set to the frozen executable
and OUT pointing to a new directory with ample storage.

~~~bash
target/release/partdown-corpus run "$IDS" "$OUT" --pilot-batch-drill \
  --cylinder --normals --closest --curvature --step-input --screw \
  --sweep --sweep-path --drawings --interference
~~~

The worker always parses each STEP on receipt. For long binary chains
the pilot can release the parsed export while keeping every STEP on
disk. A later query reloads the exact same bytes after SHA-256 validation.
No judge request is skipped, no compiler answer selects the program,
and no checker or tolerance is changed.

## Provisional Springcraft records

All 33 cases passed at 1e-7 under the opt-in interpretation. There
were 99 successful checks, one B1 and two B28 per case. No OCCT
tie-break or replacement mark was needed.

| Selection | Cases | Primary report | Input and STEP hashes |
|---|---:|---|---|
| Nine pilots | 9 | [Judge](pilot-report.json.gz) | [Hashes](pilot-hashes.csv) |
| Remaining 9–100 tools | 20 | [Judge](small-report.json.gz) | [Hashes](small-hashes.csv) |
| 400 tools, 61f3 | 1 | [Judge](large-1-report.json.gz) | [Hashes](large-1-hashes.csv) |
| 400 tools, 85a4 | 1 | [Judge](large-2-report.json.gz) | [Hashes](large-2-hashes.csv) |
| 400 tools, 9cd1 | 1 | [Judge](large-3-report.json.gz) | [Hashes](large-3-hashes.csv) |
| 400 tools, c103 | 1 | [Judge](large-4-report.json.gz) | [Hashes](large-4-hashes.csv) |

All 2,919 intermediate differences matched the binary program prefixes.
The nine and the 20 used three and two workers respectively. The last
four ran individually with disk-backed intermediate exports.
Recheck from the repository root. The second command needs the local
recordings, with one directory argument followed by the group name.

~~~bash
d=pilots/batch-drill
node "$d/check.mjs" pilot small large-1 large-2 large-3 large-4
for group in pilot small large-1 large-2 large-3 large-4
do
  python3 "$d/recording.py" /tmp/drill-1ce7 "$group" | cmp - "$d/$group-hashes.csv"
done
~~~
