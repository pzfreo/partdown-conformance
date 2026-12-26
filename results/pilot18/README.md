# Shell opening on a planar cap

> Historical results. See the [post-release retests](../main30aa.md) for updated issue assessments.

The three [shell pilots](record.json) and [remaining 21](../round18b/record.json)
all returned `kernel: missing planar shell opening at witness` on the
original and moved stock. All 24 base and edit programs matched the source
actually passed to PartUp 0.2.4. No shell STEP was produced for a reader
to measure. Each stock program alone built successfully.

[Springcraft's construction](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate.rs#L7647-L7685)
extrudes a rounded rectangle of width w and depth d to height h. The
witness (w/2,d/2,h) is interior to its top planar cap. The offline test
checks this against every actual profile. Some inward walls consume
the corner radius. The same opening failure occurs with ample radius
remaining, as in the independent control below.

[Issue #97](https://github.com/pzfreo/partup/issues/97) contains the
[standalone control](opening.part). Its four quarter circles have radius
5 mm. Each through point lies on the corresponding circle by 3² + 4² = 5².
The extrusion has width 24, depth 20 and height 10 mm. The supplied
witness is on the cap and 10 mm from its nearest edge. With
A(w,d,r) = wd − (4 − π)r², a 1 mm inward wall leaves a volume of
10 A(24,20,5) − 9 A(22,18,4) mm³. Removing the final shell line alone
gives volume 4585.39816339745 mm³ and centroid (12,10,5) by Quiddity,
as expected for the stock.

~~~sh
"$PARTUP" build results/pilot18/opening.part -o target/opening.step
~~~

[Selector evidence](../../evidence/README.md#direct-input-forms) includes
the pinned source and licence status. The selector parses on this release.
