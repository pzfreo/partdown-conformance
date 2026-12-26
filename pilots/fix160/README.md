# Partdown 2 four-point splines after PartUp #160

26 December 2026 UTC. These targeted results are separate from the
[frozen run](../../results/frozen/README.md). The
[ledger](../../results/frozen/unsupported/progress.mjs) requires exactly
the six previous [tip misses](../parabolic/tips/README.md) and 110
[cubic misses](../cubic/README.md). It compares the original operands,
features, tests, judge settings and ID sets. No previous pass or
provisional drill is in either selection.

## Method

The [pilot](pilot.ids) uses three tip cutting heights, three spline
prisms and three fillets between spline walls. Eight passed. The other
fillet reached the rolling-ball operation and PartUp declined it.
The [expansion](remaining.ids) covers all 107 other affected IDs.
The existing standalone programs were unchanged. The first attempt
ran out of filesystem entries before producing a judge report. The
completed pilot and expansion used separate temporary storage.

The [independent control](../parabolic/tips/control.part) extrudes the
area between y = x²/8 and y = 8 for 0 ≤ x ≤ 8 through 3 mm. Integration
gives volume 128 mm³ and centroid (3, 4.8, 1.5) mm. Quiddity measured
128.00000000000006 mm³ and (3.0000000000000004, 4.8, 1.5) mm.
The earlier volume was 126.93147250594147 mm³. This is an independent
check on [#160](https://github.com/pzfreo/partup/issues/160), outside
the Springcraft score.

## Reproduction

The public Linux x86-64 CLI from GitHub Actions artifact 17929069422
at [57c7ebded](https://github.com/pzfreo/partup/commit/57c7ebded570d19e057af37f8343a8e4748caf69)
reports 0.2.8 like the earlier release. Distinguish it by SHA-256.

| File | SHA-256 |
|---|---|
| Artifact ZIP | 21778a2dd664a47d4a47c8204e0a19ee441c53dea6a0957b50bbd30bf256b77b |
| Linux wheel | 3990497b6ca8d6c25ec6f5892fafb9f0d03e0d2f3117d959853d5d371e429713 |
| partup | 9312b4409c03bd5c8252509a535ee2c82e57075914e400f3ec76d3ea10829267 |

Run the offline ledger from the repository root. The loop documents
the original runs with PARTUP set to this binary and OUT a fresh
parent directory. The last command reads the recordings only and
requires the [two edge readers](../cubic/README.md).

~~~bash
node results/frozen/unsupported/progress.mjs
for batch in pilot remaining; do
  threads=2
  if [ "$batch" = remaining ]; then threads=4; fi
  target/release/partdown-corpus run "pilots/fix160/$batch.ids" "$OUT/$batch" \
    --threads "$threads" --cylinder --normals --closest --curvature --step-input \
    --screw --sweep --sweep-path --drawings --interference
done
python3 pilots/fix160/edges.py "$OUT"
~~~

## Changed results

All 116 had previously failed or been refused. The 89 passes meet
1e-7 across 1,703 checks. The pilot contributed eight passes and one
unsupported fillet, the expansion 81 passes and the other 26 misses.

| Original gap | Pass | Fail | Refused | Unsupported |
|---|---:|---:|---:|---:|
| Paraboloid tips | 6 | 0 | 0 | 0 |
| Spline prism Booleans | 53 | 0 | 1 | 6 |
| Plate cam and spline prism rim edits | 6 | 0 | 0 | 0 |
| Edge selection on spline stock | 24 | 2 | 0 | 18 |

All [44 stock witnesses](edges.csv) now lie within 10ε = 1e-6 mm of
an exported edge. Maximum measured separation was below 2.45e-12 mm
with Quiddity and 8e-15 mm with OCCT. The ordered point coordinates
come directly from the [previous misses](../cubic/edges.csv).
The [measurement harness](edges.py) matches the full edit program and
the immediately preceding stock source by exact bytes. No edge was
reselected. Eight chamfers and ten fillets now reach a finishing
operation that PartUp declines.

The seven prism misses comprise five intersection curve convergence
errors, one intersection point convergence error and one invalid result.
Four errors occur on the moved intersection. Preserve the actual
judge marks even when PartUp's numerical diagnostic says more than
the top-level outcome. See the [separated wall diagnostics](separated/README.md).

## Two reader disagreements

For turned rim fillets 4411e272ef6bba07 and 4a2e4f5b94bc0ef4, Quiddity
failed B15 with an ambiguous STEP point. OCCT timed out at 60 seconds
on volume before reaching classification. Both remain failures. The
[comparison](occt-comparison.json.gz) and [secondary report](occt-report.json.gz)
record the original timeout. A [point-only replay](points/README.md) now isolates eight Quiddity classification errors on the inner feet.

The secondary scorer requires a single ordered recording. The
[replay index](replay.py) identifies the two recorded call directories
by unique exact edit source and verifies the matching stock. It copies
their bytes into one ordered stream without rebuilding any STEP or
modifying the original four-worker report. With fresh INDEX and SECOND
paths, reproduce on the archived recordings from the repository root.

~~~bash
node pilots/fix160/check.mjs
python3 pilots/fix160/replay.py "$OUT/remaining" "$INDEX"
target/release/partdown-corpus second-opinion "$INDEX" "$SECOND"
~~~

Local primary recordings are /tmp/fix160-pilot.tar.zst and
/tmp/fix160-remaining.tar.zst. Extract each into its own OUT subdirectory
named pilot or remaining, respectively.
