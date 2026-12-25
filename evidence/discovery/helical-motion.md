# Positive helical motion in Partdown 2

These public source files were read in place. No root licence was
detected in either repository at the recorded snapshots. Rights are
unknown. Dates below are UTC snapshot commit times. No STEP output
is used as language evidence here.

* [Bonnet sleeve, lines 11–25](https://github.com/TurkisiEngineering/turkisi-cad-hub/blob/a292d275be81e9630649d639d7385da89f8040e5/yayinlar/2026-12-22-p26-igne-valf/kaynak/bonnet_sleeve.part.txt#L11-L25)
  at `a292d275be81e9630649d639d7385da89f8040e5`, 2026-12-24 19:29:43.
  Two right-hand threads specify 18 and 20 threads per inch. The cuts
  use pitch values consistent with 25.4/18 and 25.4/20 mm and 5.8
  and 9 turns. Both start with the cutting section on a plane through
  the named axis. The lower groove needs positive axial travel to reach
  the stock. The named frame has local Z along global Y.
* [Pen spring, lines 6–7](https://github.com/socraticstatic/analog-teardowns/blob/a29a621f4312fe811a10ee62d654877bd1e1c343/fountain-pen/models/capless/spring.part.txt#L6-L7)
  and [piston thread, lines 15–16](https://github.com/socraticstatic/analog-teardowns/blob/a29a621f4312fe811a10ee62d654877bd1e1c343/fountain-pen/models/piston-1929/rod.part.txt#L15-L16)
  at `a29a621f4312fe811a10ee62d654877bd1e1c343`, 2026-12-24 20:32:58.
  Both explicitly supply a helix to an additive sweep. These establish
  the grammar for the parser reproduction (archive `842f41482:diagnostics/helical-sweep/issue.md`).
  A spring alone does not distinguish radial and normal transport.

## Scope of the pilot

For a radial thread section on the XZ plane, positive pitch P about
+Z sends (x,0,z) to (x cos θ, x sin θ, z+Pθ/(2π)). Reorienting
the named frame by a half turn about X reverses the rotation and
the rise together. Both cuts use positive pitch. This is the
right-handed screw motion of a lathe tool. Its radial profile remains
in the axial plane. The projection of a trapezoidal thread onto that
plane determines the flank angle and thread width. A transverse
tube centred on a helix would not preserve those dimensions.

The construction (archive `842f41482:observed/families/screws.py`) uses that rule for
rectangular or arc-bounded grooves and the standard frame, sketch and
Boolean operations. Application to curved tools and the reversed frame
is a mathematical extension tested by the pilots. No public result
establishes all such cases. No sign rule for negative pitch, general
spatial transport, or self-intersecting cutter is inferred.
