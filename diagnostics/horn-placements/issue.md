Follow-up to #13 on the supplied Linux x86-64 PartUp CLI at `c310fa9ab6861a49434c8ad2daddef67e5749b8e` with default settings. The original #13 example now builds. These two original variations still exit 1.

Save as `placed.part` and run `partup build placed.part -o placed.step`.

```text
partdown 2
part "Half horn" {
  sketch section on place(origin:[0,0,0],z:[0,-1,0],x:[1,0,0]) {
    profile = path([0,0],arc([8,0],through:[4,-4]),arc([0,0],through:[4,4]))
  }
  ring = revolve(section,axis:y,at:0)
  sketch trim on xy(0) {
    tool = rect(20,10,center:[0,-5])
  }
  half = cut(trim,from:-6,depth:12)
}
```

Observed `half: numerical failure: face split: a hole lies in no region`. Replacing just the section support with `xz(0)` builds. Both sections are radius 4 disks in the global XZ plane centred at (4,0,0). Either sign for the local vertical gives the identical disk and full revolution.

Save as `three.part` and run `partup build three.part -o three.step`.

```text
partdown 2
part "Half horn" {
  sketch section on xz(0) {
    profile = path([0,0],arc([8,0],through:[4,-4]),arc([0,0],through:[4,4]))
  }
  ring = revolve(section,axis:y,at:0)
  sketch trim on xy(0) {
    tool = rect(10,10,center:[5,-5])
  }
  half = cut(trim,from:-6,depth:12)
}
```

Observed `face 0 (torus) loop 0 does not close in parameters after coedge 0` from (0, −π) to (2π, −π). Changing the rectangle to `rect(20,10,center:[0,-5])` builds.

Expected regularized solids satisfy (√(x²+y²) − 4)² + z² ≤ 16 with y ≥ 0 in the first example and (x ≤ 0 or y ≥ 0) in the second. Each tool spans the full axial extent. Integrating radius over the generating disk gives 4 × 16π = 64π mm³ per radian. The retained angles π and 3π/2 give volumes 64π² and 96π² mm³. The axis contact at the origin is exact. Please preserve it and verify both builds and volumes.
