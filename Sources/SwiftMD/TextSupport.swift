// SPDX-License-Identifier: Apache-2.0

extension String {
    /// The text without the line ending that ends a code block's last line.
    package var droppingFinalLineEnding: String {
        // "\r\n" is a single Character.
        guard let last, last == "\n" || last == "\r\n" || last == "\r" else { return self }
        return String(dropLast())
    }

    /// Whether a link destination may become an active link in a document:
    /// `http`, `https` and `mailto` URLs and in-document `#anchor` references.
    package var isActiveLink: Bool {
        if hasPrefix("#") { return count > 1 }
        guard let colon = firstIndex(of: ":") else { return false }
        return ["http", "https", "mailto"].contains(self[..<colon].lowercased())
    }
}

extension SemanticDocument {
    /// Whether blocks, or inlines within a block, nest deeper than `limit`,
    /// footnotes included. Block and inline nesting are counted separately, as
    /// the writers count them.
    ///
    /// The walk stops at the limit, so it is safe on any document.
    package func nests(deeperThan limit: Int) -> Bool {
        func walk(_ inlines: [SemanticInline], _ depth: Int) -> Bool {
            guard depth <= limit else { return true }
            for inline in inlines {
                switch inline {
                case .emphasis(let children), .strong(let children), .strikethrough(let children),
                    .link(_, _, let children):
                    if walk(children, depth + 1) { return true }
                default: break
                }
            }
            return false
        }
        func walk(_ blocks: [SemanticBlock], _ depth: Int) -> Bool {
            guard depth <= limit else { return true }
            for block in blocks {
                switch block.content {
                case .paragraph(let content), .heading(_, _, let content):
                    if walk(content, 0) { return true }
                case .quote(let children), .alert(_, let children):
                    if walk(children, depth + 1) { return true }
                case .list(_, _, let items):
                    for item in items where walk(item.blocks, depth + 1) { return true }
                case .table(_, let rows):
                    for row in rows { for cell in row.cells where walk(cell, 0) { return true } }
                case .code, .math, .diagram, .rule, .html: break
                }
            }
            return false
        }
        return walk(blocks, 0) || footnotes.contains { walk($0.blocks, 0) }
    }
}
