On Linux x86-64 with the default CLI at `ec626ea0733bd74c05dd694f780d33728f906f50`, the following original Partdown 2 fixture fails during parsing of a spline segment's point list.

Save as `straight.part`.

```text
partdown 2
part "Straight edge" {
  sketch plan on xy(0) {
    edge = path([0,0],line([8,0]),spline([[8,2],[8,4],[8,6]]),line([0,6]))
  }
  block = extrude(plan, 5)
}
```

Run `partup build straight.part -o straight.step` without experimental flags. It exits 1 with `straight.part:4:42: expected identifier`. Change the first spline point to [9,2] and the same parser error occurs on a curved input. Replace the whole spline with `line([8,6])` and the control builds.

Please accept the list form in a path. Independent public examples include the [shuttlecock outline, line 26](https://github.com/gerardoortega74-rgb/volante-de-badminton-3d/blob/7beab763981e05a3464361725a39c6c428eeb160/project/cuerpo.part.txt#L26) at `7beab763981e05a3464361725a39c6c428eeb160`, 2026-12-24 UTC, no detected root licence, and [blade outline, line 7](https://github.com/jeffersonpikejr/deadfall/blob/74f2a2eda0c92a7e082ec7461ec5680c570da6f3/art/models/items_b/g_knife_blade.part.txt#L7) at `74f2a2eda0c92a7e082ec7461ec5680c570da6f3`, 2026-12-22 UTC, MIT.

For a line-preserving spline with these endpoints, the current point and all three supplied points lie on x = 8 in increasing y at equal spacing. Both a cubic Bézier segment with these four points and a natural cubic interpolant follow (8,6t) for 0 ≤ t ≤ 1. That gives an 8 × 6 rectangle and a volume of 240 mm³ with centroid (4,3,2.5) mm. This conditional check avoids selecting a general spline basis. The grammar defect reproduces before curve evaluation. Please verify curved interpolation and endpoint conventions independently.
