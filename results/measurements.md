# Harness measurements

[Projection](projections.md), [section](sections.md), [display](../pilots/displays/README.md) and [assembly](../pilots/assemblies/README.md) retests account for 92 primary passes and 22 reader disagreements. The 17 pending measurements cover 13 sections and four sphere displays. Use `--drawings` for drawings and displays and `--interference` for assemblies. The table counts stock builds only. The assembly worker also built 462 intersections.

On 26 December 2026 UTC we checked all 131 requests against the
[Springcraft 3.1.1 judge](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L3126-L3185).
It asks the worker to build solids, then report observations. The original harness
did not offer these observations. Partdown 2 supplies every input.

| Request | IDs | Stock builds | Requested Springcraft response |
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
by the other 1,916. This checked compilation only. The table below uses
the original judge for subsequent measurements.

| Request | Passed | Reader disagreement | Measurement pending |
|---|---:|---:|---:|
| Sections | 17 | 13 | 13 |
| Projections | 21 | 9 | 0 |
| Assemblies | 30 | 0 | 0 |
| Displays | 24 | 0 | 4 |
| Total | 92 | 22 | 17 |

The 22 disagreements retain both reader marks. An OCCT pass alone does
not change a Quiddity miss. For the 17 open measurements we retain
the original judge mark until the full request is verified.
