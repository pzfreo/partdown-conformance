# Curvature on cones, spheres and ring tori

Use the [round 93 procedure](../pilot93/README.md). Springcraft supplies
the revolved sections. The measurement reads the exported analytic
surfaces. It does not differentiate a sampled mesh.

* On a cone the generator is straight. The outward normal's radial
  component is cos α where α is the generator's angle to the axis.
  The normal rotates by cos α dθ along a parallel of length ρ dθ
  locally. Hence the curvatures are cos α / ρ and zero.
* A sphere's unit normal is its radial vector divided by radius r.
  Both tangent derivatives have magnitude 1/r.
* A ring torus has tube radius r, major radius R and meridian angle v.
  The meridian curvature is 1/r. The parallel rate of change is
  cos v / (R + r cos v), negative on the inside of the ring.

Reverse signs for a reversed face and sort after orientation. Reject
unverified surface types. The [protocol](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/lib.rs#L531-L539)
requires the larger value first. All nine pilots and six remaining IDs
passed at 1e-7 on PartUp 0.2.5 with Quiddity 0.7.3. All 15 files matched.

~~~sh
target/release/partdown-corpus run results/pilot94/selection.ids target/p94 --normals --closest --screw --sweep --sweep-path --cylinder --curvature
target/release/partdown-corpus run results/round94/selection.ids target/r94 --normals --closest --screw --sweep --sweep-path --cylinder --curvature
~~~
