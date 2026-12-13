# Changelog

## Unreleased

### Added

- `HTMLRawPolicy.filter(HTMLRawFilter)`: raw HTML blocks and inline tags are
  passed to a host function, such as Swift-HTML's `HTMLSanitizer`, and its
  result is inserted as markup. Returning nil leaves the HTML out and reports
  `htmlOmitted`. Swift-MD gains no dependency.
- Note: code that switches exhaustively over `HTMLRawPolicy` needs a case for
  `.filter`.

## 2.0.0

Swift-MD is now one package of format writers built on one semantic document.
It no longer renders math or diagrams and no longer runs JavaScript: the host
renders them, for example with Swift-KaTeX and Swift-Mermaid, and passes the
results as artifacts. The package depends only on Swift-GFM 1.3.0.

### Added

- `SemanticDocument`, a projection of the Swift-GFM syntax tree with headings
  and anchors, alerts, task items, footnotes, math, diagrams and source byte
  ranges.
- `ArtifactRequest`, `Artifact` and `ArtifactStore` for formulas, diagrams and
  images the host supplies.
- `SemanticDiagnostic` and `WriterOutput`: writers degrade readably and report
  each fallback instead of failing.
- New writers: `HTMLWriter` (fragments, and pages as HTML, Web Archive, MHTML
  or WARC), `LaTeXWriter`, `PlainTextWriter` and `SemanticXMLWriter`.
- Rebuilt writers on the semantic document: `EPUBWriter`, `TypstWriter`,
  `DOCXWriter` and `ODTWriter`. They now write footnotes, task lists, alerts,
  internal links and pictures.

### Removed

- `MarkdownCompiler` and the HTML-only 1.x core.
- The adapter mirror (Swift-MD-Adapters): `SwiftMDBundled`,
  `SwiftMDIntegrated`, the KaTeX and Pele adapters, the Node workers and the
  command-line tool.
- The 1.x exporters and their models: `DOCXExporter`, `DOCXStyle`,
  `ODTExporter`, `TypstASTExporter`, `EPUBExporter`, `PublicationCompiler`,
  `WebPageExport`, `ExportTextOutput` and `ExportPackageZIP`.

### Migrating from 1.x

| 1.x | 2.0 |
| --- | --- |
| `MarkdownCompiler().render(markdown).html` | `HTMLWriter().body(SemanticDocument(markdown: markdown)).value.html` |
| `SwiftMDIntegrated.render(...)` | Render `document.artifactRequests` in the host, then use `HTMLWriter` |
| `DOCXExporter().render(markdown, style:)` | `DOCXWriter(options:).write(document, title:artifacts:)` |
| `ODTExporter().render(markdown, ...)` | `ODTWriter(options:).write(document, title:artifacts:)` |
| `TypstASTExporter(trustedMathRenderer:)` | `TypstWriter(mathConverter:)`; heading labels are the heading anchors |
| `EPUBExporter`, `PublicationCompiler` | `EPUBWriter(options:).write(document, metadata:artifacts:)` |
| `WebPageExport` | `HTMLWriter().page(document, ..., container:)` |
| `ExportTextOutput` | `LineEndings` and `LaTeXDocument.article(title:paper:)` in `SwiftMDText` |
| `ExportPackageZIP` | `StoredZIPArchive.encode(_:)` |
| `MarkdownEngine.render(as: .latex / .plainText / .xml)` | `LaTeXWriter`, `PlainTextWriter`, `SemanticXMLWriter` |

Highlighting is a closure, `HTMLOptions.codeHighlighter`, so the host can use
Swift-Highlight without Swift-MD depending on it.

## 1.1.0

SwiftGFM 1.1.0 supplies opt-in Markdown mathematics. Set `recognizeMath: true`
on an integrated renderer, or pass `--markdown-math` to the CLI, with KaTeX
configured. Existing calls keep their original behavior: dollar-delimited text
remains ordinary Markdown and configured `math` fences still render. Parser
limitations and diagnostics are described in the integrated rendering guide.

## 1.0.1

The experimental `SwiftMDDOCX` adapter projects the SwiftGFM AST to editable
WordprocessingML; it is distributed in the generated adapter package. Word
compatibility mode is explicitly configured. The Core runtime was unchanged.

## 1.0.0

The SwiftMD Core API retains byte-identical SwiftGFM rendering for the same
configuration and keeps optional renderer dependencies outside the root package.
The generated adapter distribution adds a single-call `SwiftMDBundled` API:
Swift highlighting, KaTeX block MathML and Pele diagram SVG. Apple uses
JavaScriptCore; Linux requires a trusted local Node executable. Precomputed
MathML and SVG do not require browser-side JavaScript.

This version documents its API, platform and security contracts and supplies
reproducible source/notice and independent scanner checks. Inline and `$$` math,
general sanitization, hard in-process resource limits and complete GFM
conformance are outside the contract. The adapter mirror is generated from the
reviewed SwiftMD source commit and retains the renderer and license notices.

## 0.1.0

Initial release of the SwiftMD core library. With the same configuration it
returns byte-identical SwiftGFM HTML. The root SwiftPM product depends on the
public SwiftGFM 1.0.1 release and does not require Node or a browser.

The source checkout also contains experimental block adapters and a CLI for
Swift-Highlight, KaTeX MathML and Pele SVG. These are not yet published as a
separate SwiftPM adapter mirror or CLI archive. The output can display its
precomputed MathML and SVG without client-side JavaScript. See the README,
extension guide and security documentation for trust and platform boundaries.

Inline and `$$` mathematics are not implemented. The published GFM corpus has
known differences from the pinned cmark backend; full conformance is not claimed.
