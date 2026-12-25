# Handover

## Direct corpus rewrite, 25 December 2026 UTC

The user stopped the autonomous goal and superseded the previous strategy.
Use the [operation boundary](AGENTS.md#springcraft-operation-boundary)
and [public evidence policy](CLEAN_ROOM.md#public-evidence).
The local archive/pre-direct-corpus branch at 842f4148287f0a25fa99931ab70264f980f0509d
preserves the prior handover, results, Python reconstruction code, workflows
and interrupted experiments. Those experiments were stopped and are excluded.
Do not resume them or reuse their scores.

All 5,217 IDs match the previous list exactly. The [inventory](suite/inventory.csv)
contains 3,149 primary program sets and 2,068 explicit gaps. Of the gaps,
893 have some earlier program and 1,175 have none. There are 16,346 Partdown
programs in total. Individual indexes name every Springcraft constructor
alternative. The pinned upstream source is unchanged. All three serializer
tests passed and an independent regeneration matched every checked-in file
under suite byte for byte.

The STEP path is now direct. NIST inputs come from the official pinned
archive. For round trips the harness copies PartUp's actual output into the
next program's directory. There is no STEP parser, mesh conversion, geometry
backend or Python verdict mapping here. PartUp 0.2.4 lacks direct STEP input
([#80](https://github.com/pzfreo/partup/issues/80)).

## Compiler observations only

Linux PartUp 0.2.4, tagged e6ebf4b71843872f512358eb67f0a4e665521980,
[wheel provenance](https://github.com/pzfreo/partup/actions/runs/51825218332).
Selected first, middle and last IDs by sorted family. Rechecked the same
nine after formatting exact world frames as xy(height). Three lofts had
declined explicit place frames. The final inputs produced these observations.

| Family and program | IDs (suffixes) | Observation |
|---|---|---|
| box-box intersection.part | 02fad487a9843fd9, 792f0c197b4f2f93, fdb69862c047be85 | Two exports. The middle call reported that the Boolean removed all material. Its Y intervals are [9.5,15.5] and [6,7]. |
| fillet-rims edit.part | 07f7419440703a54, 82a9de3f7eba52bf, fb90d67fba208893 | Three exports |
| lofts a.part | 00ec5de2ad180fe1, 76bae6d37c413dfb, f8af4eccce8c9289 | Three exports |

No pilot is credited as a case. The CLI cannot supply the full kernel
measurement interface. Use the [judge path](README.md#springcraft-scoring)
only with a supplied native PartUp protocol worker. No full run, CI or push
was performed during the rewrite. The old jobs depended on retired scripts.
Their replacement is a manually triggered corpus consistency check.
