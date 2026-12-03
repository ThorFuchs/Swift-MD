# SwiftMD adapters

[![Release](https://img.shields.io/github/v/release/ThorFuchs/Swift-MD-Adapters)](https://github.com/ThorFuchs/Swift-MD-Adapters/releases/latest)
[![Source CI](https://github.com/ThorFuchs/Swift-MD/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/ThorFuchs/Swift-MD/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)

The CI badge reports the source repository's main workflow, not an independent mirror build. For the actual generated version, consult the [mirror releases](https://github.com/ThorFuchs/Swift-MD-Adapters/releases) and `MIRROR-ORIGIN.json` for its exact producer, resource and dependency identities.

This package is generated from a committed SwiftMD source revision. Do not edit
the mirror directly; develop and report issues in the SwiftMD source repository.
`MIRROR-ORIGIN.json` records the revision, dependency versions and, when
bundled, renderer-archive integrity and file hashes.

Add the mirror to a Swift package with:

```swift
.package(url: "https://github.com/ThorFuchs/Swift-MD-Adapters.git", from: "1.4.0")
```

Add `.product(name: "SwiftMDBundled", package: "Swift-MD-Adapters")` to the
target's dependencies. The source repository remains SwiftMD; mirror releases
are generated from its reviewed commits.

When generated with `--include-locked-renderers`, the `SwiftMDBundled` product
provides a single entry point:

```swift
import SwiftMDBundled

let result = try SwiftMDIntegrated.render(
    markdown,
    svgPrefix: "unique-page-id",
    nodeExecutable: "/trusted/path/to/node", // Linux only; omit on Apple
    recognizeMath: true // opt in to Markdown mathematics
)
print(result.html)
for diagnostic in result.diagnostics { print(diagnostic.message) }
```

SwiftPM resolves the Swift dependencies and supplies the pinned KaTeX and Pele
scripts as package resources. Apple platforms run those scripts in
JavaScriptCore; Linux needs a separately installed trusted Node executable.
The SwiftHTML dependency supplies the fixture-free SwiftSoup 2.14.4 backend.
SwiftSoup/jsoup and LRUCache notices are included as adapter resources and in
the license inventory. A mirror marked as a local test must not be published.
MathML and SVG are precomputed and need no client-side JavaScript to display.
Highlighting supplies classes; the host supplies CSS.

`math` and `mermaid` code fences enable the renderers. Set `recognizeMath: true`
to enable supported `$...$` inline and `$$` delimiter-line display mathematics.
This is disabled by default. See the [math profile](https://github.com/ThorFuchs/Swift-MD/blob/main/Documentation/INTEGRATED_RENDERING.md)
for syntax and fallback limits. Give each separately rendered fragment on a
page a distinct prefix. Check diagnostics; failed blocks retain escaped source. Raw HTML and
third-party renderer output are trust boundaries, and SVG validation is not a
general sanitizer. Neither backend enforces a hard deadline or aggregate memory
cap. See `Documentation/PROCESS_ISOLATION.md` in the source repository.
The [security and resource contract](Documentation/SECURITY_CONTRACT.md)
describes the required trust and deployment boundaries.

The source, bundled scripts and third-party licenses require review before
publishing a mirror. A mirror marked `local_test_only` is never publishable.

The `SwiftMDDOCX` product provides the experimental editable DOCX projection;
see its [documentation](Adapters/SwiftMDDOCX/README.md) for supported content
and explicit fallbacks.

## License

The project's own code is licensed under [Apache-2.0](LICENSE). The generated mirror preserves the applicable licenses and notices of its bundled third-party material.


## Related projects

Independent public libraries in the Swift document and publishing ecosystem. The links describe related capabilities, not mandatory package dependencies.

| Project | Focus |
| --- | --- |
| [Swift-GFM](https://github.com/ThorFuchs/Swift-GFM) | GFM parsing, typed Markdown ASTs, source positions and rendering. |
| [Swift-MD](https://github.com/ThorFuchs/Swift-MD) | Markdown-to-HTML compilation and document export adapters. |
| [Swift-HTML](https://github.com/ThorFuchs/Swift-HTML) | HTML parsing, querying and DOM transformation. |
| [Swift-Highlight](https://github.com/ThorFuchs/Swift-Highlight) | Source-code tokenization, HTML and native text highlighting. |
| [Swift-KaTeX](https://github.com/ThorFuchs/Swift-KaTeX) | TeX formula rendering and SwiftUI vector PDF artwork. |
| [Swift-Mermaid](https://github.com/ThorFuchs/Swift-Mermaid) | Mermaid diagram rendering and SwiftUI vector PDF/SVG artwork. |
| [Swift-Math-Engine](https://github.com/ThorFuchs/Swift-Math-Engine) | Native mathematical notation, layout and export engine (in development). |
| [Swift-Typst](https://github.com/ThorFuchs/Swift-Typst) | Embedded Typst compilation and PDF generation. |
| [SwiftUI-SpeechWaveform](https://github.com/ThorFuchs/SwiftUI-SpeechWaveform) | Native SwiftUI waveform for read-aloud and audio playback. |
