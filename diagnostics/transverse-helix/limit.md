# [PartUp #72](https://github.com/pzfreo/partup/issues/72)

Please remove the fixed 100-turn ceiling on Partdown 2 helix sweeps. This follows #57. The clearer diagnostic works in 0.2.3, but valid longer sweeps are still rejected. This is a request for additional capacity. No public language maximum is assumed.

Tested with the official v0.2.3 Linux x86-64 wheel at a4ad44b6d6618b089539006d73cc3136ea0f8f26. Save this original control as guide.part.

```text
partdown 2
part "Twisted guide" {
  frame spindle = place(origin:[0,0,0],z:[0,0,1],x:[1,0,0])
  sketch disk on xy(0) {
    region = circle(r:0.25,center:[1,0])
  }
  guide = sweep(disk,along:helix(pitch:1,turns:128,about:spindle))
}
```

```sh
for n in 100 101 128; do
  sed "s/turns:128/turns:$n/" guide.part > "guide-$n.part"
  partup build "guide-$n.part" -o "guide-$n.step"
done
```

100 exports. Both 101 and 128 exit with the message `helix turn count N must be positive and at most 100`.

At turn parameter u, the disk centre is (cos(2πu), sin(2πu), u) and the disk is horizontal. Height increases strictly, so the sections do not intersect. Each has area π/16 mm². The volume for N turns is Nπ/16 mm³, giving 8π mm³ and cap centres (1,0,0) and (1,0,128) for N = 128.

Please support these in a single sweep, without clipping the count or degrading geometry. Preserve input validation and checked resource handling. Include regression tests for the boundary and for invalid counts. Please publish a pinned Linux wheel and SHA-256 when ready for independent retesting.
