# Adapters 1.5.0 — transfer qualification

The generated mirror candidate was qualified in [run 47165825605](https://github.com/ThorFuchs/Swift-MD/actions/runs/47165825605) on macOS and Linux, including exact cross-host ZIP equality. The source-side generator PR #20 merged at `0701082f0be4a8c93a9bbdc5c4775fc7e504994a`. The actual generated mirror is [Swift-MD-Adapters PR #3](https://github.com/ThorFuchs/Swift-MD-Adapters/pull/3).

- Released Core: `92e1e20f571a40099c2e2183f3a094859565e59d`.
- Mirror approved base: `0aa292d8bd7209a31ae162866f714c55a7019d1a`.
- Transferred candidate: `f0479a59bf761f4b066e0cde7fd7e4f500890be3`.
- Expected Git tree: `c397ada39516524a5ab34e5f21d55bcafd1d1d2b`.
- Qualified outer archive: artifact 15756645877, SHA-256 `3af2c5e88786870423ecf350eb796372b3797dfdf88443d08d820ae12950322a`.
- Inner candidate ZIP SHA-256: `b0e271762f04bd1998e8dda203c3c1afae33c40e1fd2a9ec8c9de88cb47d00c0`.
- All 79 paths, SHA-256 values and file modes were independently checked. The exact Git tree was calculated from the archived bytes before transfer. The mirror has five changed paths and no added CI files; original renderer assets are identical.

This workflow clones the real public mirror from an advertised candidate branch or main, verifies the exact requested commit and tree, exports that Git tree, checks it against the immutable qualification archive, and reruns the real published-producer consumer, mirror tests, CLI identity and independent DOCX witness on two hosts. It compares the rebuilt candidate inventory and ZIP bytes against the original qualification artifact. The mirror itself stays a generated-only repository. The workflow never publishes or pushes a tag. After protected mirror merge, dispatch with the actual final-main commit and `main` to qualify that exact identity before release. A synthetic mirror tag inside the disposable consumer proof is not a public release.
