# Typst

`TypstWriter` writes Typst markup. It does not compile it: the host passes
`TypstDocument.source` and `TypstDocument.files` to a Typst compiler such as
Swift-Typst and controls fonts, page setup and the compiler's limits.

`source` is `TypstDocument.prelude` followed by the body. The prelude defines
the helpers the body uses (`md-alert`, `md-task`, `md-image`). A host with its
own template can use `body` with a prelude of its own that defines them.

## Math

Typst does not read TeX. The writer uses, in this order:

1. `mathConverter`, a trusted closure that turns TeX into Typst math;
2. a picture artifact (SVG, PDF, PNG or JPEG), aligned on its baseline;
3. the TeX as code, with a `math-as-source` diagnostic.

## Labels

A heading's anchor becomes its label, so `#anchor` links and PDF outlines
work. `TypstDocument.headings` lists them. Footnotes referenced more than once
are written once and referred to by label. Footnotes can't nest: a footnote
referenced from another footnote is appended to it, and the reference shows its
number.

Text is escaped so that no Markdown text is read as Typst markup or code.
Pictures are stored as `assets/image-NNNN.ext` in `files`.
