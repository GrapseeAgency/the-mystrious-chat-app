import SwiftUI
import ImageIO

/// The app's own emoji artwork, bundled from `apps/shared/emoji-pack/` (scripts/build-emoji-pack.mjs):
/// `emoji-pack.json` lists every emoji with its sheet and cell, `emoji-pack-a<n>.webp` are 16×16
/// sheets of 96 px cells, `emoji-names.json` carries CLDR names and keywords for search.
///
/// Message text on iPhone is drawn by the system font, which is already Apple's artwork - the same
/// drawings this pack is cut from - so only the picker needs the sheets. They give the grid, the
/// category tabs and the search the same emoji the messages show.
final class PulseEmojiPack {
    struct Entry: Identifiable {
        let id: String
        let char: String
        let tab: Int
        let sheet: Int
        let column: Int
        let row: Int
    }

    static let shared = PulseEmojiPack()

    let cell: Int
    let tabs: [String]
    let entries: [Entry]
    /// Display name first, then the shortcode and CLDR keywords, all lower case.
    let words: [String: [String]]

    private let crops = NSCache<NSString, UIImage>()
    private var sheets: [Int: CGImage] = [:]
    private let lock = NSLock()

    init(bundle: Bundle = .main) {
        func url(_ name: String, _ type: String) -> URL? { bundle.url(forResource: name, withExtension: type) }
        func object(_ url: URL?) -> Any? {
            guard let url, let data = try? Data(contentsOf: url) else { return nil }
            return try? JSONSerialization.jsonObject(with: data)
        }
        var cell = 96
        var tabs: [String] = []
        var entries: [Entry] = []
        var words: [String: [String]] = [:]
        if let root = object(url("emoji-pack", "json")) as? [String: Any],
           let rows = root["entries"] as? [[Any]] {
            cell = root["cell"] as? Int ?? 96
            tabs = (root["tabs"] as? [[Any]])?.compactMap { ($0.count > 1) ? ($0[1] as? String) : nil } ?? []
            entries = rows.compactMap { row in
                guard row.count > 5, let id = row[0] as? String, let char = row[1] as? String else { return nil }
                return Entry(id: id, char: char, tab: (row[2] as? Int) ?? 0, sheet: (row[3] as? Int) ?? 0,
                             column: (row[4] as? Int) ?? 0, row: (row[5] as? Int) ?? 0)
            }
        }
        if let names = object(url("emoji-names", "json")) as? [String: [String]] {
            for (id, list) in names { words[id] = list.map { $0.lowercased() } }
        }
        self.cell = cell
        self.tabs = tabs
        self.entries = entries
        self.words = words
        crops.countLimit = 2_000
    }

    var isLoaded: Bool { !entries.isEmpty }

    /// Emoji in one category, in the pack's order.
    func browsing(tab: Int) -> [Entry] { entries.filter { $0.tab == tab } }

    /// The CLDR display name, for accessibility.
    func name(of entry: Entry) -> String { words[entry.id]?.first ?? entry.char }

    /// Emoji whose name or keywords match every word of the query, best first.
    func search(_ query: String) -> [Entry] {
        let phrase = query.trimmingCharacters(in: .whitespacesAndNewlines).lowercased()
        guard !phrase.isEmpty else { return [] }
        let wanted = phrase.split(whereSeparator: { $0.isWhitespace }).map(String.init)
        var scored: [(score: Int, order: Int, entry: Entry)] = []
        for (order, entry) in entries.enumerated() {
            if entry.char.contains(phrase) { scored.append((0, order, entry)); continue }
            guard let list = words[entry.id], let name = list.first else { continue }
            var worst = 0
            for word in wanted {
                let hit = list.firstIndex { $0.contains(word) }
                // The display name outranks its keywords: exact, suffix, prefix, substring in turn.
                let score: Int
                if hit == nil { score = 6 }
                else if name == word { score = 0 }
                else if name.hasSuffix(word) { score = 1 }
                else if name.hasPrefix(word) { score = 2 }
                else if name.contains(word) { score = 3 }
                else if hit! <= 2 { score = 4 }
                else { score = 5 }
                worst = max(worst, score)
            }
            if worst < 6 { scored.append((worst, order, entry)) }
        }
        return scored.sorted { ($0.score, $0.order) < ($1.score, $1.order) }.map { $0.entry }
    }

    /// The emoji's artwork. Cheap once cropped: calls wait on the lock only while a sheet decodes.
    func image(for entry: Entry) -> UIImage? {
        let key = entry.id as NSString
        lock.lock()
        defer { lock.unlock() }
        if let hit = crops.object(forKey: key) { return hit }
        var sheet = sheets[entry.sheet]
        if sheet == nil, let url = Bundle.main.url(forResource: "emoji-pack-a\(entry.sheet)", withExtension: "webp"),
           let source = CGImageSourceCreateWithURL(url as CFURL, nil) {
            sheet = CGImageSourceCreateImageAtIndex(source, 0, nil)
            // Four decoded sheets at most; decoding one is a few milliseconds.
            if sheets.count >= 4 { sheets.removeAll(keepingCapacity: true) }
            sheets[entry.sheet] = sheet
        }
        guard let sheet, let crop = sheet.cropping(to: CGRect(x: entry.column * cell, y: entry.row * cell, width: cell, height: cell)) else { return nil }
        let image = UIImage(cgImage: crop)
        crops.setObject(image, forKey: key)
        return image
    }
}

/// One emoji in the picker grid. Its own artwork arrives off the main thread.
private struct PulseEmojiTile: View {
    let entry: PulseEmojiPack.Entry
    let side: CGFloat
    let showsBackground: Bool

    @State private var artwork: UIImage?

    var body: some View {
        Group {
            if let artwork {
                Image(uiImage: artwork).resizable().scaledToFit()
            } else {
                // The system glyph meanwhile, which is the same drawing.
                Text(entry.char).font(.system(size: side * 0.72))
            }
        }
        .frame(width: side, height: side)
        .background(showsBackground ? Circle().fill(PulseTheme.accent.opacity(0.12)) : nil)
        .task(id: entry.id) {
            let entry = entry
            let loaded = await Task.detached(priority: .userInitiated) { PulseEmojiPack.shared.image(for: entry) }.value
            if !Task.isCancelled { artwork = loaded }
        }
        .accessibilityLabel(PulseEmojiPack.shared.name(of: entry))
    }
}

/// The emoji picker: recents and one tab per category in WhatsApp's order, plus search over the
/// CLDR names. Tapping inserts the character into the draft - ordinary Unicode, which the room then
/// sends like any typed text.
struct PulseEmojiPickerSheet: View {
    let onPick: (String) -> Void

    @Environment(\.dismiss) private var dismiss
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    @AppStorage("pulse.emoji-recents.v1") private var recentsRaw = ""
    @State private var tab = 0
    @State private var query = ""
    @State private var detent: PresentationDetent = .medium

    private var seasonal: Bool { botanicalTheme.seasonalAppearance != nil }
    private var accent: Color { seasonal ? PulseTheme.emberGlowTop : PulseTheme.accent }

    private static let recentLimit = 24
    private static let recentTab = -1
    private var recents: [String] {
        recentsRaw.split(separator: "\u{1F}").map(String.init).filter { !$0.isEmpty }
    }

    /// What the grid shows right now: search results, or the open tab.
    private var shown: [PulseEmojiPack.Entry] {
        let pack = PulseEmojiPack.shared
        if !query.trimmingCharacters(in: .whitespaces).isEmpty { return pack.search(query) }
        if tab == Self.recentTab {
            let byChar = Dictionary(pack.entries.map { ($0.char, $0) }, uniquingKeysWith: { first, _ in first })
            return recents.prefix(Self.recentLimit).compactMap { byChar[$0] }
        }
        return pack.browsing(tab: tab)
    }

    var body: some View {
        VStack(spacing: 10) {
            Capsule()
                .fill(seasonal ? PulseTheme.hairlineStrong : Color.secondary.opacity(0.4))
                .frame(width: 36, height: 4)
                .padding(.top, 8)
            HStack(spacing: 8) {
                Image(systemName: "magnifyingglass").foregroundStyle(.secondary)
                TextField("Search emoji", text: $query)
                    .textInputAutocapitalization(.never)
                    .autocorrectionDisabled()
                if !query.isEmpty {
                    Button { query = "" } label: { Image(systemName: "xmark.circle.fill").foregroundStyle(.secondary) }
                        .accessibilityLabel("Clear search")
                }
            }
            .padding(.horizontal, 12)
            .frame(height: 38)
            .background(Capsule().fill(PulseTheme.accent.opacity(0.10)))

            // Category tabs follow the search field away.
            if query.isEmpty {
                ScrollView(.horizontal, showsIndicators: false) {
                    HStack(spacing: 6) {
                        tabChip("Recent", icon: "clock", tab: Self.recentTab)
                        ForEach(Array(PulseEmojiPack.shared.tabs.enumerated()), id: \.offset) { index, name in
                            tabChip(name, icon: nil, tab: index, entry: PulseEmojiPack.shared.browsing(tab: index).first)
                        }
                    }
                    .padding(.horizontal, 12)
                }
            }

            if !PulseEmojiPack.shared.isLoaded {
                Spacer()
                Text("Emoji artwork is not bundled in this build")
                    .font(.footnote)
                    .foregroundStyle(.secondary)
                Spacer()
            } else if shown.isEmpty {
                Spacer()
                Text(query.isEmpty ? "No recent emoji" : "No emoji match")
                    .font(.footnote)
                    .foregroundStyle(.secondary)
                Spacer()
            } else {
                ScrollView {
                    LazyVGrid(columns: [GridItem(.adaptive(minimum: 46, maximum: 54), spacing: 2)], spacing: 2) {
                        ForEach(shown) { entry in
                            Button {
                                PulseHaptics.tap()
                                remember(entry.char)
                                onPick(entry.char)
                                dismiss()
                            } label: {
                                PulseEmojiTile(entry: entry, side: 44, showsBackground: false)
                            }
                            .buttonStyle(.plain)
                        }
                    }
                    .padding(.horizontal, 8)
                    .padding(.bottom, 12)
                }
            }
        }
        .presentationDetents([.medium, .large], selection: $detent)
    }

    private func tabChip(_ title: String, icon: String?, tab chipTab: Int, entry: PulseEmojiPack.Entry? = nil) -> some View {
        let selected = tab == chipTab
        return Button {
            PulseHaptics.tap()
            tab = chipTab
        } label: {
            HStack(spacing: 5) {
                if let entry {
                    PulseEmojiTile(entry: entry, side: 20, showsBackground: false)
                } else if let icon {
                    Image(systemName: icon).font(.system(size: 12, weight: .semibold))
                }
                Text(title).font(.caption.weight(.semibold))
            }
            .foregroundStyle(selected ? PulseTheme.onAccent : PulseTheme.textSecondary)
            .padding(.horizontal, 12)
            .frame(height: 32)
            .background(Capsule().fill(selected ? accent : PulseTheme.accent.opacity(0.08)))
        }
        .buttonStyle(.plain)
        .accessibilityAddTraits(selected ? .isSelected : [])
    }

    private func remember(_ char: String) {
        recentsRaw = ([char] + recents.filter { $0 != char }).prefix(Self.recentLimit).joined(separator: "\u{1F}")
    }
}
