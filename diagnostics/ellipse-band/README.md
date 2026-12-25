# Ellipse regions on c310fa9

[UpPart #14](https://github.com/pzfreo/uppart/issues/14) includes the
[washer and independent derivation](issue.md). Both outer.part and
annulus.part build on the [new wheel](../c310/README.md).

The additional oval-turn.part coupon intersects the ellipse with
the positive half-plane inside a finite rectangle covering the
right half. Turning that region about local y would give the
spheroid with equatorial radius 6 and polar radius 4, volume
4π·6²·4/3 = 192π mm³. The CLI reports the same standalone-outline
restriction before that construction completes. This checks a route
to spheroids separately from the successful single ellipse extrusion.
