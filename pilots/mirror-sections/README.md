# Mirror joins and sections, 26 December 2026 UTC

[Original nine-case record](record.json) from PartUp 0.2.5 and Quiddity
0.7.3. First, middle and last sorted IDs in each family. Reproduce with

~~~sh
target/release/partdown-corpus run pilots/mirror-sections/selection.ids target/mixed137 --drawings --normals --closest --step-input --cylinder
~~~

All three mirror joins passed. Count them only in the [family review](../../results/pilot86/README.md).
All six section pilots missed B35. In the coincident plane group one
result was open and two returned zero closed curves. All three axial
cylinder results were open. The [requested cuts](../../results/pilot120/README.md)
have closed boundaries. Preserve these provisional results separately
pending a second reader. No compiler diagnosis or section expansion.
All six section builds matched the [stock and STEP hashes](../../results/measurement-inputs.csv).
