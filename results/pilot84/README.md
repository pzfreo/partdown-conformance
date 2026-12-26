# Box and cylinder crossings, repeated holes and shaft clearances

These nine pilots and nine additional requests use PartUp 0.2.5.
The [many-hole generator](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate.rs)
cuts each cylinder in order. The source files repeat that history,
including all 100 cuts for each 10 by 10 plate. Springcraft also asks
for intermediate builds. Each runs through the ordinary CLI.

The plate has side n times the pitch p. Hole radii r are less than
0.35p, so neighbours do not touch and edge clearance exceeds 0.15p.
At thickness t the material volume before the crossing operand is
t n²(p² − πr²). The plate has n² distinct through holes. These cases
are separate from the batch difference_all operation.

All nine pilots passed at 1e-7. All 72 distinct programs were
reached and matched their saved sources byte for byte.
All nine additional cases also passed at 1e-7 with all 72 programs
matched. Replay each selection with --normals --closest --screw --sweep.
