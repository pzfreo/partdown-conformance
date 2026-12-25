# Required rejection of nonpositive dimensions

PartUp 0.2.3 on Linux x86-64 passed nine [pilots](pilot/outcomes.csv) and six
[additional cases](expand/outcomes.csv) under Springcraft 3.1.1 B18. These
15 results are **refused-as-required**, separate from strict geometry.
The published combined ledger and its 428 exclusions remain unchanged.

These tests use ordinary circle and rectangle sketches and extrude.
See the [PartUp language reference](../../evidence/discovery/partup-reference.md).
The supplied radius is preserved even when negative. A disk of negative
radius has no points, a zero-radius disk has no area, and the product of
a square or disk with a zero-length interval has no solid interior.
The five square profiles are checked edge by edge before conversion.
Every program retains the input placement and actual dimension.

The opt-in adapter sends only required rejections to the original judge.
The judge receives an invalid-input response only for a matching
dimension error and no STEP output. Incorrect errors, unsupported
operations, timeouts and crashes earn no credit. A successful build goes
to the judge as a solid. The live translator and standalone driver use
different paths. No universal language diagnostic is inferred from
PartUp. Other implementations need their own diagnostic mapping.

The three groups have five members each. Select first, middle and last
by ID in each. Expand the two remaining IDs only after all three pass
both ways. Use a fresh directory and the [pinned executable](../../diagnostics/release023/README.md).

~~~sh
cargo build --release --locked --manifest-path original/Cargo.toml --features observed --bins
python3 -B observed/rejections/test_dimensions.py
python3 -B observed/rejections/check.py observed/rejections audit
python3 -B observed/rejections/check.py target/dimensions-new run
~~~
