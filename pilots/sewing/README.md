# Loose STEP faces · 26 December 2026 UTC

The exporter kept the loose STEP faces but dropped the sewing tolerance
from every [case index](../../suite/cases/sewing-0c740abaaaaa1c4d/index.json).
It now records `requested_sew_tolerance_mm` alongside the unchanged file.
This is an argument to the modelling operation, independent of the judge's
1e−7 mm measurement tier. All 28 requests remain unsupported, label B.

* [24 generated prisms](../../upstream/suite/src/generate.rs#L8916-L8944)
  have independently displaced faces, some with reversed orientation.
  A corner shared before the shifts can separate by at most twice the
  maximum displacement of 0.0001 mm. [Springcraft](../../upstream/suite/src/generate.rs#L486-L490)
  [passes](../../upstream/suite/src/run.rs#L3744-L3762) ten times this
  bound, 0.002 mm. Rebuilding the original prism would bypass the operation.
* The [four fixed inputs](../../upstream/suite/src/generate/files.rs#L378-L429)
  carry the argument in their own Sewn or Unsewn variant. A ball, cone
  and lens prism must close. For the two squares a 1 mm separation is
  500 times the sewing tolerance. They cannot enclose a solid. A generic
  import refusal does not satisfy that request.

The [public Partdown 2 grid examples](../../evidence/discovery/dec26/phoenix/grids/README.md)
accept point grids. PartUp's [surface guide](https://github.com/pzfreo/partup/blob/eae07193d950b8868ce1119e7965829ed9295e7c/docs/guide/partdown-2/reference/surfaces.md#sewn-cutting-strips)
documents sewn cutting strips and its [import guide](https://github.com/pzfreo/partup/blob/eae07193d950b8868ce1119e7965829ed9295e7c/docs/guide/partdown-2/reference/imports.md#L116)
describes solid stock. The [version 3 preview](https://github.com/pzfreo/partup/blob/eae07193d950b8868ce1119e7965829ed9295e7c/docs/guide/partdown-3/index.md)
also leaves this operation unresolved. All three guides are Apache-2.0,
commit eae07193d950b8868ce1119e7965829ed9295e7c dated and accessed
2026-12-26 UTC. No reviewed form accepts both loose STEP faces and the
requested joining tolerance. No compiler defect is inferred.

From the repository root, verify all [pre-change digests](inputs.sha256)
and the four original fixture byte streams, then compare a fresh export.
Neither command asks a compiler to build CAD.

~~~bash
set -eu
d=pilots/sewing
node "$d/check.mjs"
out=$(mktemp -d)
awk '{print $2}' "$d/inputs.sha256" > "$out/sew.ids"
cargo run --locked --release -- export "$out/sew.ids" "$out/export"
node "$d/check.mjs" "$out/export"
~~~
