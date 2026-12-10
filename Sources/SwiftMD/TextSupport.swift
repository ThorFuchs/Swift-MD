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
