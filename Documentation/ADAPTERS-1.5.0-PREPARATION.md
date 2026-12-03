# Swift-MD-Adapters 1.5.0 — generated distribution candidate

Swift-MD 1.4.0 is publicly released at `92e1e20f571a40099c2e2183f3a094859565e59d`, with exact tree `7b1c0a7ab2b8051f2b43fc46892a6faaa46656a5`. Final-main [qualification run 47145769552](https://github.com/ThorFuchs/Swift-MD/actions/runs/47145769552) passed both platforms. This follow-up only changes source-side release tooling; it does not rewrite the released tag, historical lockfiles, runtime source or mirror main.

## Evidence contract

- Linux artifact 15746816640, SHA-256 8c51fff3cbf8bc97d15546b4afb577234805da53a2273b3ac57b96fad2be1ea8.
- macOS artifact 15746297533, SHA-256 7b6577af3b214c98b373247e122598905a625fb68ab7fc5122a41ac0abe61e30.
- Validate both archive digests, exact tagged commit/tree, all nine actual lock graphs, before/after byte equality and cross-host graph equality.
- Generate only from a clean worktree of the exact 1.4.0 release; verified public tags and original pinned npm resources/licenses remain mandatory. No unqualified new resolution is substituted for historical evidence.
- The generated 1.5.0 manifest uses compatible lower bounds Swift-MD 1.4.0, Swift-GFM 1.2.0, Swift-Highlight 1.1.0 and Swift-HTML 0.1.1 (0.1.x only). Explicit Swift tools 6.4 matches the transitive GFM requirement. The existing macOS/iOS floors and mirror product scope remain unchanged; EPUB and ODT stay separate source packages.

## Qualification and transfer

Generate independently on macOS and Linux, verify a disposable versioned consumer using the real public producer tags, then run mirror root tests and CLI identity checks against the actual resolver graph. Compare candidate ZIP bytes and file/mode inventories. Retain the two host receipts and one verified candidate archive. The workflow has read-only repository permissions and cannot push, merge or publish a mirror. The generated candidate is not the final mirror release until its exact contents have been transferred into a scoped mirror PR, reviewed, qualified and tagged. No manual mirror edits.
