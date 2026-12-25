# Partdown 2 conformance

The [case inventory](suite/inventory.csv) covers all **5,217 Springcraft 3.1.1 IDs**.
Each directory in [suite/cases](suite/cases) records the requested operation, any
standalone programs and any missing capability. **There is no native score yet.**
The previous percentage combined geometry reconstructions and results from
different releases. None of those results carry over.

| Case status | IDs |
|---|---:|
| Primary Partdown programs supplied | 3,149 |
| Only the stock or an earlier step can be expressed | 893 |
| No supported program | 1,175 |
| Total | 5,217 |

These are source counts. The 16,346 files include separate operands, Boolean
orders, changed placements and intermediate programs. A supplied program can
still fail, be declined by PartUp, or need queries the CLI cannot answer.
For example, the 33 NIST programs use direct STEP import, which PartUp 0.2.4
declines ([#80](https://github.com/pzfreo/partup/issues/80)).

## What gets compiled

* Prefer the exact Partdown command. The [serializer](src/partdown.rs)
  writes the supplied frame, profiles, section order, parameters and point
  selectors. It does not solve for or generate the result of an edit.
* When a primitive constructor is absent, the only accepted replacement is
  [Springcraft's own stand_in](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/model.rs).
  The [runner](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs)
  allows box and cylinder inputs as extrusions, and sphere, cone and torus
  inputs as revolutions when those native constructors are absent.
  The dedicated primitive tests and direct invalid-constructor tests cannot
  use this exception. Each index lists replacements per program.
* A request for a solid offset, a face move, a two-sided split, a draft edit
  or a specialized blend needs that operation. No sketch adjustment, partition,
  multiple simpler edits, limit solid or replacement tool is accepted.
  Unsupported entries remain in the denominator.
* The [exporter](src/corpus.rs) reads the pinned Springcraft inputs offline.
  It uses Springcraft's own moved operands, arc parameterization and STEP
  fixtures. Placement and unit conversion only translate input form.
  No compiler feedback selects a different program. In a chain, each program
  replays the prior history before the requested operation.
* [build.py](build.py) stages files and calls the supplied executable. It never
  interprets STEP, translates geometry or assigns a verdict. STEP round trips
  pass the previous build's actual file unchanged to the next program.

## Build one program

With PARTUP set to the supplied executable, choose a new output directory.
No Rust installation is needed for a checked-in example.

~~~sh
python3 build.py fillet-rims-07f7419440703a54 edit.part target/rim
~~~

Or invoke a compiler on the [program](suite/cases/fillet-rims-07f7419440703a54/edit.part)
directly. The [box intersection](suite/cases/box-box-02fad487a9843fd9/intersection.part)
and [its index](suite/cases/box-box-02fad487a9843fd9/index.json) illustrate
the two Springcraft-provided operand substitutions. For external NIST inputs,
fetch the archive below first. The wrapper stages the exact file as input.step.

## Reproduce the inputs

Use a recent stable Rust toolchain, Git, Bash and Python 3. The pinned
Springcraft tree lives in the ignored upstream directory. Its fetch script
checks the source archive's SHA-256. The National Institute of Standards and
Technology is the source of the NIST inputs. See [terms](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/nist/NOTICE).

~~~sh
git clone https://github.com/springcraft-ai/brep-conformance.git upstream
git -C upstream checkout --detach a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269
python3 upstream/nist/fetch.py
bash verify.sh
~~~

Verification regenerates the corpus into a new directory, checks all files
byte for byte and runs serializer tests. It does not run the benchmark.

## Springcraft scoring

Only the original Springcraft runner can award credit. The separate
`judge` command passes an explicit list of IDs to that runner and connects
it directly to a Springcraft protocol worker. The worker must be supplied
by PartUp and comply with the [adapter contract](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/doc/contract.md#what-an-adapter-may-do).
The judge obtains its operations and expectations from Springcraft. It does
not read the standalone examples or any historical results.

~~~sh
printf '%s\n' fillet-rims-07f7419440703a54 > target/selection.ids
cargo run --locked --release -- judge target/selection.ids target/report.json "$PARTUP_WORKER"
~~~

The ordinary 0.2.4 build CLI is not a protocol worker. It does not expose
the required area, validity and classification interface. This repository
does not supply another kernel to answer those calls. A successful STEP
export or a CLI error therefore earns no automatic credit.

See [language evidence](evidence/README.md), [clean-room rules](CLEAN_ROOM.md)
and [handover](HANDOVER.md).
