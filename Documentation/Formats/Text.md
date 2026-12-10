# LaTeX, plain text and XML

The `SwiftMDText` product holds three writers.

## LaTeX

`LaTeXWriter` writes a document body and the pictures it uses.
`LaTeXDocument.article(title:paper:)` wraps the body in a complete article
that compiles with pdfLaTeX, XeLaTeX or LuaLaTeX; `LaTeXDocument.packages`
lists the packages the body needs, for hosts with their own preamble.

Math is passed through as TeX only when it uses no command that reaches
outside the document, such as `\input`, `\write` or `\def`, and only the math
environments of amsmath. Other math becomes a picture artifact (PDF, PNG or
JPEG) or verbatim source with a `math-as-source` diagnostic. Compile the
output without shell escape.

## Plain text

`PlainTextWriter` writes readable text: underlined headings, `>` quotes,
indented code, list markers, aligned tables, `label <url>` links and numbered
footnotes at the end. `width` wraps paragraphs (0 keeps them on one line), and
`lineEndings` chooses LF or CRLF.

## XML

`SemanticXMLWriter` writes the semantic document as XML in the
`urn:swift-md:semantic-document:2` namespace, with source byte ranges as
`source-start` and `source-end` attributes. It is meant for inspection and for
tools that want the structure without a Markdown parser.
