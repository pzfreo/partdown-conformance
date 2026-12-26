# One full Springcraft run

The [score](../../README.md#springcraft-311--26-december-2026) comes from
the [original report, gzip compressed](report.json.gz). [Changed cases](changes.md)
compare the outcome and result fields for each ID with the archived judge
records referenced by the [historical index](../cases.csv). No cases
were retried or replaced. The 21 [priority overlaps](../../evidence/holds/lead-overlap.csv)
entered through the same complete upstream catalogue. The hold on
unconfirmed material remains. No held source or STEP was used.

## Frozen inputs

* [Harness and inputs](https://github.com/pzfreo/partdown-conformance/commit/f7e8575b501358c859123085b009c525f8675165), Partdown 2.
* [Springcraft 3.1.1](https://github.com/springcraft-ai/brep-conformance/tree/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269), seed 1 including 33 NIST cases. Original tolerances and judge, 60-second protocol limit.
* [PartUp 0.2.7 main build](../../pilots/main1ce7/README.md#binary-provenance) at 1ce7465686495f40186c64ca3e4d331ef01c74fd. The installed Linux x86-64 executable SHA-256 was verified before and after the run.
* Quiddity 0.7.3, locked dependencies. No OCCT substitutions.
* The uncompressed judge report SHA-256 is `9ae6d3e645e62cab89e661136bd839d63104b439480dd3c33fe8260bcb298f24`.

## Verify without running any cases

From the repository root with Node 22 or newer, run
`node results/frozen/check.mjs`. It checks the original report hash,
configuration, all 5,217 IDs in order, the four counts and the complete
[delta](changes.json). It compares each old outcome to its actual record,
including the distinction between measured passes and accepted refusals.

## Reproduce on a fresh machine

Follow the [setup instructions](../../README.md) including the
NIST fixtures and set PARTUP to the pinned executable. Run
`bash results/frozen/run.sh target/new-full-run` only when a new full
run is intended. [The script](run.sh) verifies the CLI and all inputs
before the single judge call. Timings and worker assignments vary.
Springcraft restores case order before writing report.json. The four
worker sessions have independent recording indices. Single-session
replay and the automatic OCCT replay command cannot use this layout.
Any secondary measurement must identify the exact matching export.
