# Harness measurements pending

[Projection](projections.md), [section](sections.md) and [display](../pilots/displays/README.md) retests account for 62 primary passes and 22 disagreements. The remaining 47 IDs cover 13 sections, four sphere displays and 30 assemblies. The first two queries are available with `--drawings`. Assembly interference is still missing.

On 26 December 2026 UTC we checked all 131 requests against the
[Springcraft 3.1.1 judge](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L3126-L3185).
It asks the worker to build solids, then report observations. The original harness
did not offer these observations. Partdown 2 supplies every input.

| Request | IDs | Builds | Requested Springcraft response |
|---|---:|---:|---|
| Sections including coincident, axial and near-crest cuts | 43 | 43 | Curves in the requested plane at the specified tolerance |
| Projections | 30 | 30 | Visible and hidden curves in the requested view |
| Assemblies | 30 | 1,922 | Intersection volume and separation for each candidate pair |
| Displays | 28 | 28 | Triangles, normals and crease data |
| Total | 131 | 2,023 | |

The [serializer](../src/corpus.rs) supplies the same stock as the judge for
[projection](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L3642),
[display](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L3731)
and sections. For [assemblies](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L3872-L3935)
Springcraft itself supplies each placed primitive. Each occurrence gets
a separate program. There is no need for assembly syntax or a fused model.

All [input and output hashes](measurement-inputs.csv) come from successful
PartUp 0.2.5 builds. To reproduce one, substitute the first two CSV fields
in `"$PARTUP" build "suite/cases/$id/$program_stem.part" -o "$program_stem.step"`.
The first group covered 107 files from pilots 116, 117 and 120, followed
by the other 1,916. This checked compilation only. All original unsupported
marks stand until the worker answers the actual calls and the judge runs.

Quiddity 0.7.3 exposes section curves and classified projections through
its kernel's hlr module. Neither function takes the judge's tolerance
directly. Verify sampling, coordinates and visibility before advertising
support. Mesh triangles alone cannot settle the display checks. Keep any
assembly intersection construction inside Partdown and PartUp. Never
substitute expected curves, inferred clearance or a stock build for a mark.
