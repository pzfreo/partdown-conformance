Default Linux x86-64 CLI at `ec626ea0733bd74c05dd694f780d33728f906f50`. Save this original example as `horn.part`.

```text
partdown 2
part "Half horn" {
  sketch section on xz(0) {
    profile = path([0,0],arc([8,0],through:[4,-4]),arc([0,0],through:[4,4]))
  }
  ring = revolve(section,axis:y,at:0)
  sketch trim on xy(0) {
    tool = rect(20,10,center:[0,-5])
  }
  half = cut(trim,from:-6,depth:12)
}
```

Run `partup build horn.part -o horn.step`. Exit 1 with `half: numerical failure: face split: a hole lies in no region, on the torus face 0 of solid 0 of input 0 about (0.0000, 0.0000, 0.0000)`.

The meridian is a radius 4 disk centred at radius 4. Its revolution just touches the axis. The cutter covers the entire negative-y half including the throat. The regularized result should satisfy (√(x²+y²) − 4)² + z² ≤ 16 and y ≥ 0. Its planar section at y = 0 consists of two radius 4 disks tangent at the origin. Their interiors are disjoint. The half-volume is π times the first radial moment of the generating disk, π × 4 × 16π = 64π² mm³. Retain the exact axis contact.

Two controls build successfully on this wheel. Remove the trim sketch and cut to get the full horn. Alternatively retain the trim and shift all four meridian points one millimetre radially outwards, replacing [0,0], [8,0], [4,-4], [4,4] by [1,0], [9,0], [5,-4], [5,4] throughout. This gives a half ring without the pinch. Please cover the axis-contact split independently of those controls.
