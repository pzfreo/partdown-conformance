# Fillet around a pocket with two convex spline corners

On Linux x86-64 PartUp 0.2.3 (a4ad44b6d6618b089539006d73cc3136ea0f8f26), run `partup build smooth.part -o smooth.step`. The error describes a sharp corner at (−4,0,6) that needs a tangent patch and reports a self-intersection. Removing the fillet builds. Replacing the splines by circular arcs through (0,±2) with the same endpoints and moving the two witnesses onto those arcs also builds.

## Independent section check

Both splines interpolate four points. On the parameter interval [−1,1], the interior chord-length stations are ±s with s = 3/(3+√41). The lower cubic is x = (4−b)t + bt³, y = 2(t²−1)/(1−s²), with b = (1.5−4s)/(s³−s) ≈ −0.7810655034. Hence x′ ≥ 4+2b > 2.43 and x′y″−y′x″ = 4(4−b−3bt²)/(1−s²) > 0. Reflection gives the upper curve. Together they bound a convex lens K with sharp ends.

For the requested radius r = 0.5, the pocket section remains K from z = 2 up to 5.5. At 5.5 ≤ z ≤ 6, expand K outward by the disk of radius d = r − √(r²−(z−5.5)²). This is the quarter circle in each normal plane. At each tip the two outward offsets meet a circular arc of radius d centred on the tip, tangent to both. This constructs the missing corner patches. Convexity prevents offset crossings. The section at z = 5.8 has d = 0.1 and spans x = −4.1 to 4.1. At the top it spans −4.5 to 4.5, well inside the plate.

Please support this two-edge fillet and verify the section widths and tangencies.

[PartUp #79](https://github.com/pzfreo/partup/issues/79) contains the original [reproducer](smooth.part), [unfilleted control](blank.part) and [arc control](pocket.part).
