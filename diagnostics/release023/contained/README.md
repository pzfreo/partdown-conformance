# Contained twisted sweeps on PartUp 0.2.3

[Live](pilot/live.csv) · [Standalone](pilot/outcomes.csv) · [Expansion](expand/outcomes.csv)

In the box frame the 10 mm spindle runs from (3,3,1) to (3,3,11)
inside a 6 × 6 × 12 box. The swept circle has radius 0.5 and its
centre stays 1.5 from the axis. In each box direction the greatest
transverse displacement is bounded by twice the length of that
direction's projection onto the spindle's transverse plane.
The axial coordinate is affine in height. Checking each end against
both box planes therefore proves strict containment, including after
a rigid move. Union returns the box and intersection the sweep.
Both subtraction orders remain genuine cuts. For 128 turns the
two 64-turn segments meet after an integer number of revolutions
and have the same pitch, 10/128. See [PartUp #72](https://github.com/pzfreo/partup/issues/72).

The three round 89 sewing controls, the 4/4/16-turn triple and
the single 64-turn pilot passed live and standalone. The other
16-turn case also passed in expansion. All eight passes duplicate
strict IDs already recorded. The 128-turn cases reached the
unchanged 60-second limit. The failing step varied for b9dd1be5123dbfad.
Both partial archives contain eight unique requests. No extra credit.

~~~sh
p=observed/families/contained.py
python3 -B "$p" diagnostics/release023/contained audit
python3 -B "$p" target/contained-new pilot
python3 -B "$p" target/contained-new expand
~~~
