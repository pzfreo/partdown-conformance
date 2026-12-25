# Second constructions on UpPart 0.2.2

The [selection](complements.csv) identifies eight previous attempts and one
new post. The catalogue keeps earlier failures when a retry also fails.
All nine live outcomes matched [standalone replay](complements/pilot/outcomes.csv).

* All three post feet passed at 1e-7. Each independent negative tool
  rounds the full circle where the sphere meets a post side. Trim the
  extended post with every such tool, then unite with the sphere. Each
  fillet therefore acts on the boundary retained by the final solid.
  See the [control](../../../diagnostics/direct-operations/README.md).
* Splitting a spindle meridian at its equator after offsetting its disk
  leaves two halves whose revolutions cover the desired union. All three
  failed B15 with 3, 9 and 223 disagreeing samples respectively.
* Opening the shell before rounding gives concentric outside and inside
  radii r and r−wall. All three returned ambiguous STEP points at B15.

The posts exhaust this group. Neither failing family qualifies for expansion.
To reproduce from the root with the adapter built and UPPART set, run

```sh
python3 -B observed/direct/exercise.py observed/direct/followup/complements.csv target/new-complements pilot
python3 -B observed/direct/check.py followup/complements pilot
```
