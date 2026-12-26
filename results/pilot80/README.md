# Invalid finishes and reversed loft sections

The [initial nine](before-correction/record.json) exposed a harness
classification error. PartUp 0.2.5 diagnosed three reversed lofts
with `loft sections must advance monotonically`. Springcraft
[requires rising heights](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/lib.rs#L691-L696).
The worker now reports invalid input only for this exact diagnostic on
a loft with a matching profile count and a descending adjacent pair.
Equal or rising heights and unrelated diagnostics do not qualify.

The repeat used the same nine IDs and identical input hashes. All nine
and all 15 further requests passed by required refusal. These include
eight reversed lofts and 16 excessive fillets on plates and hole rims.
All 40 primary programs matched. The initial report carries no score.
