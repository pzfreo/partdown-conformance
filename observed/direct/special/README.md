# Specialized Springcraft requests using ordinary operations

[Fillet manifest](reductions.csv) · [Pilots](reductions/pilot/outcomes.csv) ·
[Expansion](reductions/expand/outcomes.csv) · [Construction](../reductions.py)

UpPart 0.2.2 passed all nine pilots and all 33 further cases at 1e-7
in both modes. These versions exercise ordinary edge fillets. They
establish no new syntax for specialized requests.

* For 24 face pairs, intersect the two supporting lines across the
  intermediate edge. Replace that edge by the sharp intersection in
  the fillet input. The two inward parallels at distance r have a
  unique common centre because the determinant is positive. Orthogonal
  projection onto the original finite sides gives the same two tangent
  points as the face blend. Fillet the new upright through that intersection.
* For 12 prisms, the two tangent setbacks on each side sum to less
  than its length. The vertical fillets therefore have separate contact
  intervals. Apply the requested radii in witness order.
* For six closed rims the two radii coincide. Both witnesses are on
  the same upper circular edge. One constant fillet covers that loop.

Use the observed adapter built with the release instructions in
[the 0.2.2 record](../../../diagnostics/release022/README.md).

~~~sh
dir=$(mktemp -d)
for phase in pilot expand; do
  python3 -B observed/direct/check.py special/reductions "$phase"
  python3 -B observed/direct/exercise.py observed/direct/special/reductions.csv "$dir" "$phase"
done
~~~
