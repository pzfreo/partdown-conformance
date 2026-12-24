# Native UpPart replay

[Run metadata](run.json) · [All outcomes](outcomes.csv) · [Historical live report](../../observed/reports/outcomes.csv) · [How to replay](../../suite)

Springcraft assigned the same outcome and result to **all 5,217 IDs** in the historical run, a fresh live recording and the standalone replay. The 2,793 passes comprise 2,781 at 1e-7 and 12 refusals expressly permitted by the judge. Neither family pilot was enabled.

| Outcome | Live | Replay |
| --- | ---: | ---: |
| Pass | 2,793 | 2,793 |
| Fail | 26 | 26 |
| Refused | 11 | 11 |
| Unsupported | 1,959 | 1,959 |
| Crash | 0 | 0 |
| Timeout | 0 | 0 |
| Excluded | 428 | 428 |

The historical adapter distinguishes invalid input from other refusals. The portable driver protocol has one refusal response. The bridge reports it to Springcraft as a failed operation and retains the compiler's message. Five reversed intersections therefore have different reason text. UpPart reports a self-crossing region at the same coordinates in both runs. All five remain refused, with no credit.

- [touching-curved-profiles-aac09ee1f9c24e1d](../../suite/cases/touching-curved-profiles-aac09ee1f9c24e1d)
- [touching-curved-profiles-b019e9b48b4516ed](../../suite/cases/touching-curved-profiles-b019e9b48b4516ed)
- [touching-curved-profiles-e4e8e16fb50f1581](../../suite/cases/touching-curved-profiles-e4e8e16fb50f1581)
- [touching-curved-profiles-e7f6d78a612d71b1](../../suite/cases/touching-curved-profiles-e7f6d78a612d71b1)
- [touching-curved-profiles-f01df5a83f836b79](../../suite/cases/touching-curved-profiles-f01df5a83f836b79)

Run from the repository root to compare outcomes by ID.

```sh
python3 suite/compare.py observed/reports/outcomes.csv results/standalone/outcomes.csv
```
