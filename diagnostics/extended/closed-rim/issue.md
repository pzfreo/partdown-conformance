PartUp 0.2.4 on Linux x86-64, e6ebf4b71843872f512358eb67f0a4e665521980.
A constant-radius round on a circular rim is refused when the wall
contact crosses a smooth subdivision for the entire circumference.
This isolates a closed rolling path on a surface of revolution.

Save this original program as `sleeve.part`.

```text
partdown 2
part "Sleeve" {
  sketch section on xz(0) { outline = path([1,0],line([5,0]),line([5,3.9]),spline([[5,3.95],[5,4]]),line([1,4])) }
  blank = revolve(section,axis:y,at:0)
  finish = fillet(edges(near: [5,0,4]),0.5)
}
```

Run in a fresh directory.

```sh
partup build sleeve.part -o sleeve.step
sed 's/spline(\[\[5,3.95\],\[5,4\]\])/line([5,4])/' sleeve.part >straight.part
partup build straight.part -o straight.step
sed 's/),0.5)/),0.05)/' sleeve.part >small.part
partup build small.part -o small.step
```

The first build exits 1 with no STEP. It reports “a rolling-ball fillet
whose contact lies on the next face all round a closed chain”. Both
controls build. An unsplit wall represented by
`spline([[5,1],[5,2],[5,4]])` also builds at radius 0.5.
Reversing the representation to
`spline([[5,1],[5,2],[5,3.9]]),line([5,4])`
reports invalid input and says the blend does not fit.

**Expected geometry**

The wall segments are collinear at radius 5. The bore radius is 1
and height is 4. The stock exports at volume 96π mm³. A radius r
round has its centre at (5−r,4−r) in the meridian. At r = 0.5 the
wall contact is at z = 3.5, past the artificial split at 3.9. At
r = 0.05 it remains on the upper patch. Neither circle touches the bore.

Subtract the first radial moment of the removed square minus quarter
disk times 2π. The remaining volume is

    96π − 2π ((5−r)r²(1−π/4) + r³/6).

At 0.5 this predicts 299.9450640557563 mm³. The straight and unsplit
controls measure 299.94506405575646 and 299.94506405575635. At 0.05
the prediction is 301.5760776039816 and the measured volume is
301.5760776039818 mm³. The split should preserve that construction
for both radii. The measurements are from the supplied PartUp executable.
