# Swift-MD

> [!IMPORTANT]
> **This repository is archived and no longer maintained.** Its successor is
> [Swift-Markdown-Engine](https://github.com/ThorFuchs/Swift-Markdown-Engine), which contains the semantic document and all writers.
> The released versions of this package stay available.

Swift-MD turns Markdown into documents. It parses with
[Swift-GFM](https://github.com/ThorFuchs/Swift-GFM), projects the syntax tree
into one semantic document, and writes that document as HTML, EPUB, Typst,
DOCX, ODT, LaTeX, plain text or XML.

Swift-MD does not render math or diagrams itself and runs no JavaScript. The
host renders them with the tools it already uses, such as Swift-KaTeX and
Swift-Mermaid, and hands the results to the writers. Anything the host does not
supply is written in a readable form and reported as a diagnostic.

## Products

| Product | Output |
| --- | --- |
| `SwiftMD` | The semantic document, artifacts, diagnostics and a stored ZIP encoder |
| `SwiftMDHTML` | XHTML fragments and pages as `.html`, `.webarchive`, `.mhtml` or `.warc` |
| `SwiftMDEPUB` | EPUB 3 packages |
| `SwiftMDTypst` | Typst source, ready for a Typst compiler such as Swift-Typst |
| `SwiftMDDOCX` | Word documents |
| `SwiftMDODT` | OpenDocument text documents |
| `SwiftMDText` | LaTeX, plain text and a semantic XML document |
| `SwiftMDExport` | PDF page selection and rewriting, PDF rasterizing and archive inspection |

The package depends only on Swift-GFM. It supports macOS 15, iOS 18 and
visionOS 2, and builds and tests on Linux. The PDF helpers in `SwiftMDExport`
need Apple frameworks.

## Install

```swift
.package(url: "https://github.com/ThorFuchs/Swift-MD.git", from: "3.0.0")
```

Then add the products you use, for example
`.product(name: "SwiftMDHTML", package: "Swift-MD")`.

## Use

```swift
import SwiftMD
import SwiftMDDOCX
import SwiftMDHTML

let document = try SemanticDocument(markdown: markdown)

// Render what the document asks for: formulas, diagrams and images.
var artifacts = ArtifactStore()
for request in document.artifactRequests {
    switch request {
    case .math(let tex, let display):
        artifacts.add(Artifact(data: try renderSVG(tex, display), format: .svg), for: request)
    case .diagram(let language, let source):
        artifacts.add(Artifact(data: try renderDiagram(language, source), format: .svg), for: request)
    case .image(let destination):
        if let png = loadImage(destination) { artifacts.add(Artifact(data: png, format: .png), for: request) }
    }
}

let page = try HTMLWriter().page(document, title: "Report", artifacts: artifacts)
let word = try DOCXWriter().write(document, title: "Report", artifacts: artifacts)
for diagnostic in page.diagnostics + word.diagnostics { print(diagnostic.message) }
```

`renderSVG`, `renderDiagram` and `loadImage` stand for the host's own code.
For Typst, the host can also pass a function that writes formulas as native
Typst math, for example with Swift-Math-Engine's `SwiftMathTypst`; see the
DocC article *Native Typst math with SwiftMathTypst*.
Every writer returns a `WriterOutput` with its value and its diagnostics.
Writers throw only for invalid options, nesting deeper than 64 levels, or
output over a size limit.

## Documentation

- [Formats](Documentation/Formats) describes each writer, what it needs from
  the host and how it degrades.
- The DocC catalog in `Sources/SwiftMD/SwiftMD.docc` covers the semantic model,
  artifacts and the security model. Build it with `sh Scripts/build-docc.sh`.
- [CHANGELOG.md](CHANGELOG.md) lists the changes from 1.x, including how to
  migrate.

## Development

```bash
swift test
```

```bash
swift format lint --strict --recursive Sources Tests Package.swift
```

Some tests also check the output with external tools when they are installed:
LibreOffice (`soffice`) for DOCX and ODT, `typst` and `pdftotext` for Typst,
`pdflatex` for LaTeX and `epubcheck` for EPUB. Without them those checks are
skipped.

## License

Apache 2.0. See [LICENSE](LICENSE) and the notices in
[ThirdPartyLicenses](ThirdPartyLicenses).
