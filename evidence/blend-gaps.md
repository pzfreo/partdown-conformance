# Partdown 2 blend evidence

The [finishing guide](https://github.com/pzfreo/partup/blob/e6ebf4b71843872f512358eb67f0a4e665521980/docs/guide/partdown-2/reference/finishes.md)
(PartUp implementation documentation, commit e6ebf4b71843872f512358eb67f0a4e665521980,
Apache-2.0, accessed 2026-12-25 UTC) and the [public design review](discovery/dec25/README.md)
support selecting edges for a radius fillet. The following requests require
additional controls that we could not establish from that material. Reopen
these expressivity findings if further public evidence supplies them.
Springcraft records unsupported before the edit. Each checked-in program
covers only the starting solid.

## Round 27

The [three section and selection requests](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/lib.rs#L460-L518)
are recorded in the [pilot](../results/pilot27/record.json) and
[expansion](../results/round27/record.json).

* Conic blends specify both a setback and a shoulder fraction ρ. For a
  right angle and setback s a circular arc has its centre at (s,s) and
  its midpoint at (s−s/√2,s−s/√2). Measured from the chord midpoint
  (s/2,s/2) toward the origin this fixes ρ at √2−1. A radius alone
  cannot control ρ independently.
* G2 blends must match zero curvature at the planar contacts and have
  the specified centre radius. A circular section has curvature 1/r
  even at its contacts.
* A face fillet rolls a ball touching two selected faces across the
  [intervening bevel](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/blends.rs#L284-L331).
  These faces have no shared edge to select.

## Round 29

The [pilot](../results/pilot29/record.json) and [expansion](../results/round29/record.json)
use [three-way corners and ribs](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/lib.rs#L484-L528).

* Both setback families specify where three fillets stop and require a
  single corner patch. One additionally requires matching curvature
  throughout. Selecting three edges and a radius leaves the independent
  stop distance unspecified.
* A full round replaces a middle face using three face witnesses. Its
  radius follows from tangency to all three faces. Even where half the
  rib width gives that radius, substituting a pair of edge edits would
  change the requested operation.

## Round 30

The [pilot](../results/pilot30/record.json) and [expansion](../results/round30/record.json)
request [radius varying with length](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/lib.rs#L448-L457).
All 36 requests have distinct endpoint radii and a witness specifying
the starting end. At distance x along an edge of length L, the radius
must be r₀ + (r₁−r₀)x/L. This applies along arcs and where the supporting
faces meet tangentially. A constant radius fails at least one endpoint.
