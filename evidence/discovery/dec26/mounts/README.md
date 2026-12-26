# Full hardware mount survey

On 26 December 2026 UTC we checked all 374 text bundles at
[mkim1/maker-hardware-mounts](https://github.com/mkim1/maker-hardware-mounts/tree/1680499a74a0f3d9a84accbea276dfbf6c3bb1aa),
commit 1680499a74a0f3d9a84accbea276dfbf6c3bb1aa of 26 December 2026
04:44:36 UTC. Both the [root licence](https://github.com/mkim1/maker-hardware-mounts/blob/1680499a74a0f3d9a84accbea276dfbf6c3bb1aa/LICENSE)
and the [plugin licence](https://github.com/mkim1/maker-hardware-mounts/blob/1680499a74a0f3d9a84accbea276dfbf6c3bb1aa/plugins/maker-hardware-mounts/LICENSE)
are MIT. The [register](files.csv) gives permalinks, Git blob IDs, membership
in the [first sample](../mounts.csv) and one-based line numbers within
each bundle. The archive has no .step or .stp paths.

The 19 earlier files account for 62 headers. The other 355 add 1,164.
All 1,226 embedded Partdown programs declare **version 3**. None adds
Partdown 2 evidence. Counts are occurrences across files, including
repeated designs. No compiler calls or STEP measurements were made.

| Observed form | Calls | Scope |
|---|---:|---|
| [Polygon offset](https://github.com/mkim1/maker-hardware-mounts/blob/1680499a74a0f3d9a84accbea276dfbf6c3bb1aa/plugins/maker-hardware-mounts/skills/maker-hardware-mounts/parts/ab001.txt#L19) | 196 | All take a polygon in the sketch. No parallel solid or selected face offset is demonstrated. |
| [Extrusion draft](https://github.com/mkim1/maker-hardware-mounts/blob/1680499a74a0f3d9a84accbea276dfbf6c3bb1aa/plugins/maker-hardware-mounts/skills/maker-hardware-mounts/parts/ca002.txt#L19) | 118 | The argument tapers a new extrusion. It leaves the existing-face selection and neutral plane questions open. |
| Depth cut | 703 | One outline and a depth per call. |
| [Loft cut](https://github.com/mkim1/maker-hardware-mounts/blob/1680499a74a0f3d9a84accbea276dfbf6c3bb1aa/plugins/maker-hardware-mounts/skills/maker-hardware-mounts/parts/ea001.txt#L23-L26) | 59 | The list names the foot and top sketches of one rib. The subsequent pattern repeats the feature. Neither proves subtraction of arbitrary independent solids in one call. |

This is a lexical screen of embedded source. The [checker](screen.mjs)
ignores facts sections, quoted strings and line comments, lists the call
names and checks the argument forms above. It verifies Git blob IDs against
the earlier sample and writes only metadata. A missing call name here
does not establish a language limitation. No benchmark outcome changes.

## Reproduce with GNU tar, Bash and Node 24

From the repository root, use the pinned GitHub tarball. The two streams
supply the ordered text bytes and their lengths without extracting files.

~~~bash
set -euo pipefail
d=evidence/discovery/dec26/mounts
archive=$(mktemp)
gh api repos/mkim1/maker-hardware-mounts/tarball/1680499a74a0f3d9a84accbea276dfbf6c3bb1aa > "$archive"
tar xOf "$archive" --wildcards '*/parts/*.txt' |
  node "$d/screen.mjs" 3< <(LC_ALL=C tar tvf "$archive") |
  cmp - "$d/files.csv"
~~~
