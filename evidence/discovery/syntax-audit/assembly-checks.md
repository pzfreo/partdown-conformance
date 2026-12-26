# Assembly checks and requested outputs

All 30 [assembly retests](../../../pilots/assemblies/README.md) passed using Partdown intersections and Quiddity measurements. The earlier survey below concerns direct language support.

Rechecked 26 December 2026 UTC. [The assembly cases](../../../results/pilot116/README.md)
need [both a shared volume and a gap](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/lib.rs#L288-L293).
The public examples below establish statements about collisions and
clearance. They leave numeric reporting, tangency and penetration depth
unresolved. A fixed assembly snapshot alone cannot answer these queries.

| Version | Pinned source | Revision date | Licence | Observation |
|---|---|---|---|---|
| 2 | [Badminton assembly](https://github.com/gerardoortega74-rgb/volante-de-badminton-3d/blob/7beab763981e05a3464361725a39c6c428eeb160/project/main.asm.txt#L8) | 24 Dec 2026 | No root licence detected | Collision check with no argument |
| 3 | [Car assembly](https://github.com/captrambo/mjx-hypercar-printable-rc-car/blob/8372ebc1a0623d8dbeacafa5eac39393bcb11814/project/main.asm.txt#L142) | 25 Dec 2026 | No root licence detected | Explicit empty sweep list |
| 3 | [Case](https://github.com/neuroZ68/personal-manufacturing/blob/454dd547005ac5df78a84ef236888ff351079c5f/examples/pi-wall-case/claude-3d-builds/main.asm.txt#L21-L24) | 25 Dec 2026 | MIT | Collision check and three minimum clearances of 1 mm |
| 3 | [Servo assembly](https://github.com/neuroZ68/personal-manufacturing/blob/454dd547005ac5df78a84ef236888ff351079c5f/examples/servo-bracket/claude-3d-builds/main.asm.txt#L8-L9) and [component STEP](https://github.com/neuroZ68/personal-manufacturing/blob/454dd547005ac5df78a84ef236888ff351079c5f/examples/servo-bracket/bracket.step) | 25 Dec 2026 | MIT | Clearance compared with zero. The STEP has one manifold solid and no assembly occurrences. It provides no measurement of assembled clearance. |

The [PartUp placement guide](https://github.com/pzfreo/partup/blob/de126d200b919e148648ec82ab6e59f0f071a851/docs/guide/partdown-2/reference/assemblies.md)
(26 Dec 2026, Apache-2.0) documents coincident frame origins with aligned
axes when same_way is true. The original [pair](contact/pair.asm) uses
two instances of the same [cube](contact/block.part). At spacing 3 the
overlap is (4 − 3) × 4 × 4 = 16 mm³. At spacing 6 the gap is 2 mm.

~~~sh
mkdir -p target/contact
cp evidence/discovery/syntax-audit/contact/* target/contact/
cd target/contact
sed '/check no_collisions/d' pair.asm >plain.asm
sed 's/\[3,0,0\]/[6,0,0]/' pair.asm >apart.asm
"$PARTUP" build plain.asm -o plain.step
"$PARTUP" build pair.asm -o pair.step
"$PARTUP" build apart.asm -o apart.step
~~~

PartUp 0.2.5 exported the unchecked placement and rejected both checks
at line 9 column 22 expecting an equals sign. [PartUp #104](https://github.com/pzfreo/partup/issues/104)
captures this parser observation. The controls are outside the benchmark.
It would be premature to attribute 30 assembly gaps to that diagnostic.

## Other requested outputs

Re-screened the [same pinned sample](README.md#argument-review-and-version-separation-25-december-2026-utc)
of 5,826 version 2 and 873 version 3 source texts. After deduplicating
bytes and removing double-quoted strings and line comments, search
case-insensitively for identifiers followed by an opening parenthesis
with any of the following substrings.

~~~text
collis|clash|interfer|clearance|distance|contact|overlap|section|project|displa|drawing|sew|stitch|mesh|thicken
~~~

The matches were one version 2 and five version 3 no_collisions calls
and four version 3 clearance calls. A second exact-name search for
view, draw, silhouette, hidden_line, slice, tessellate, triangulate,
solidify and knit found none. The observed split calls specify a half.
They do not demonstrate section-curve output. These lexical observations
can miss aliases or statement syntax. They support further investigation
of sections, hidden lines, display data, sewing and thickening. They
establish no language prohibition.
