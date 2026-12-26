# Springcraft handover · 26 December 2026 UTC

[PR #3](https://github.com/pzfreo/partdown-conformance/pull/3) covers the initial audit and [PR #4](https://github.com/pzfreo/partdown-conformance/pull/4) the frozen run.
The [single-build score](README.md) supersedes the [mixed history](HANDOVER-history.md).
Keep the [evidence hold](evidence/holds/RAVEN.md) and separate Partdown 3 placement hold in force.
Keep unpublished material on the local archive branch. Use isolated branches for review.
All ten final pipe tees passed with native tubes. Axial seam rotation is implicit.
The PR was pushed at f7e8575b5 before the only run of 5,217 cases.
Frozen PartUp 1ce7465686495f40186c64ca3e4d331ef01c74fd, Quiddity 0.7.3,
Springcraft 3.1.1 seed 1, four workers, 31 min 29 s. No retries or CI.
3,770 pass, 27 fail, 25 refused, 1,395 unsupported. All IDs verified.
Run `node results/frozen/check.mjs` offline. Do not replace individual marks.

[All 33 changes](results/frozen/changes.md) were previous passes.
16 contact union refusals, six uncertified gaps, eight B18 fillets now
unsupported and three B17 area failures. [Both readers](results/frozen/lofts/README.md)
confirm the area changes. Volumes differ on the pre-import STEP.
PartUp #149 tracks these failures. The 24 other failures remain under #114.
The full local recording is /tmp/springcraft-1ce74656-full/recording.tar.zst.

## Follow-ups to the original 1,395 · 26 December 2026 UTC

Run `node results/frozen/unsupported/progress.mjs`. Add `--csv` for [one row per original ID](results/frozen/unsupported/README.md#current-follow-up-by-id) including holds and issue leads.
115 current-source passes, 33 misses, two corrected inputs awaiting checks, 1,245 incomplete (208 without programs, 1,037 partial). [28 sew inputs](pilots/sewing/README.md) retain 0.002 mm explicitly. Still B.
Passes include eight B18 worker recoveries, [nine prisms](pilots/low-degree/README.md),
three self-crossings and [three periodic turns on 0.2.8](pilots/v028/README.md).
Two earlier B18 dip passes used literal closure. The new plots were not rerun.
[Both quintics](evidence/profile-audit/README.md#can-the-periodic-plots-in-partup-028-cover-the-last-two-splines) remain B. All 17 spans exclude cubic paths.
[PartUp #160 follow-up](pilots/fix160/README.md) on 57c7ebded recovered 89 of 116.
[PartUp #167](pilots/fix160/separated/README.md) isolates separated spline walls. [Crossing walls](pilots/fix160/crossed/README.md) #174 covers three more. Seven prism Booleans and 18 declined finishes remain. [Two B15 failures](pilots/fix160/points/README.md) are measuring faults, still scored as failures.
[Turned prisms](pilots/fix160/turned/README.md) filed as #168 and #169. [Smooth joins](pilots/fix160/joins/README.md) #170 covers ten candidates. Six inner contacts still hit #113.
[Sharp tips](pilots/fix160/sharp/README.md) #171 and #173 cover eight candidates. #172 is a separate STEP defect.
[33 drill batches](pilots/batch-drill/README.md) passed provisionally under --pilot-batch-drill.
All 2,919 sequential cuts verified. Seek Springcraft review before counting these.
[Two public v3 wing pairs](evidence/discovery/dec26/legs/README.md) and an original control support PartUp #175. [Outward offsets](pilots/offset/outward/README.md) #176 confirms the stock mask misses the added layer. No Springcraft credit.
[37 v3 shells](pilots/v3/closed-stock/README.md) checked on original stock only. See independent review prompt.
All [994 available partial inputs](results/frozen/unsupported/README.md#which-pending-cases-have-tested-inputs) matched build records. [250 new stocks](pilots/offset/stocks/README.md) include 14 seam lookup misses. [Three outward edits passed](pilots/offset/projection/README.md) with a perpendicular projection.
No passing retests or further sweeps. CI is manual. Keep all holds including [phone lead #180](evidence/discovery/dec26/phone/README.md) pending independent review.
[WIP on outward masks](pilots/offset/placed/README.md) has nine new pilot passes outside the 115, seven generated but unrun. Resume there before checking suite inputs. [PartUp #178](pilots/fix167/README.md) remains open.
