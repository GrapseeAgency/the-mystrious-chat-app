import SwiftUI

/// Same offline Unicode catalog for the inline editor and queued thread parts.
private enum UpdateEmojiFamily: String, CaseIterable, Identifiable {
    case faces = "Expressions", hearts = "Hearts", hands = "Gestures", things = "Everyday things"
    var id: Self { self }
}

private struct UpdateEmojiChoice: Identifiable {
    let glyph: String
    let name: String
    let family: UpdateEmojiFamily
    let aliases: String
    var id: String { name }

    static let all: [Self] = [
        .init(glyph: "😀", name: "Grinning face", family: .faces, aliases: "smile happy grin হাসি খুশি"),
        .init(glyph: "😄", name: "Smiling face", family: .faces, aliases: "smile happy হাসি হেসে আনন্দ"),
        .init(glyph: "😂", name: "Tears of joy", family: .faces, aliases: "laugh lol হাসি কান্না"),
        .init(glyph: "🥹", name: "Holding back tears", family: .faces, aliases: "cry emotional চোখের জল আবেগ"),
        .init(glyph: "😊", name: "Blushing smile", family: .faces, aliases: "smile happy লাজুক হাসি"),
        .init(glyph: "😍", name: "Heart eyes", family: .faces, aliases: "love ভালোবাসা প্রেম চোখ"),
        .init(glyph: "🥰", name: "Face with hearts", family: .faces, aliases: "love loved স্নেহ ভালোবাসা"),
        .init(glyph: "😎", name: "Sunglasses", family: .faces, aliases: "cool চশমা কুল"),
        .init(glyph: "🤔", name: "Thinking", family: .faces, aliases: "think ভাবনা চিন্তা"),
        .init(glyph: "🫠", name: "Melting face", family: .faces, aliases: "melt গলে গরম"),
        .init(glyph: "🥳", name: "Party face", family: .faces, aliases: "party celebrate পার্টি উৎসব"),
        .init(glyph: "😮", name: "Surprised", family: .faces, aliases: "shock wonder অবাক বিস্ময়"),
        .init(glyph: "❤️", name: "Red heart", family: .hearts, aliases: "love valentine লাল হৃদয় হার্ট ভালোবাসা"),
        .init(glyph: "💙", name: "Blue heart", family: .hearts, aliases: "love নীল হৃদয় হার্ট"),
        .init(glyph: "💛", name: "Yellow heart", family: .hearts, aliases: "love হলুদ হৃদয় হার্ট"),
        .init(glyph: "🧡", name: "Orange heart", family: .hearts, aliases: "love কমলা হৃদয় হার্ট"),
        .init(glyph: "🤍", name: "White heart", family: .hearts, aliases: "love সাদা হৃদয় হার্ট"),
        .init(glyph: "💔", name: "Broken heart", family: .hearts, aliases: "heartbreak ভাঙা হৃদয় হার্ট"),
        .init(glyph: "👍", name: "Thumbs up", family: .hands, aliases: "like yes ঠিক লাইক বুড়ো আঙুল"),
        .init(glyph: "👏", name: "Clapping hands", family: .hands, aliases: "applause হাততালি তালি"),
        .init(glyph: "🙌", name: "Raised hands", family: .hands, aliases: "hooray celebration দুই হাত উল্লাস"),
        .init(glyph: "🙏", name: "Folded hands", family: .hands, aliases: "please thanks prayer প্রার্থনা ধন্যবাদ"),
        .init(glyph: "🤝", name: "Handshake", family: .hands, aliases: "deal handshake করমর্দন"),
        .init(glyph: "👋", name: "Wave", family: .hands, aliases: "hello bye waving হ্যালো বিদায় হাত নাড়া"),
        .init(glyph: "✨", name: "Sparkles", family: .things, aliases: "shine twinkle ঝিলিক আলো"),
        .init(glyph: "🔥", name: "Fire", family: .things, aliases: "hot flame আগুন"),
        .init(glyph: "🎉", name: "Celebration", family: .things, aliases: "party confetti উৎসব উদযাপন"),
        .init(glyph: "⭐", name: "Star", family: .things, aliases: "night তারকা তারা"),
        .init(glyph: "🌻", name: "Sunflower", family: .things, aliases: "flower ফুল সূর্যমুখী"),
        .init(glyph: "🌙", name: "Moon", family: .things, aliases: "night চাঁদ"),
        .init(glyph: "☕", name: "Coffee", family: .things, aliases: "tea drink কফি চা"),
        .init(glyph: "💡", name: "Idea", family: .things, aliases: "light bulb বুদ্ধি ধারণা বাতি"),
        .init(glyph: "🎵", name: "Music", family: .things, aliases: "music song গান সুর"),
        .init(glyph: "📷", name: "Camera", family: .things, aliases: "photo picture ছবি ক্যামেরা"),
        .init(glyph: "🌈", name: "Rainbow", family: .things, aliases: "color রংধনু রামধনু"),
        .init(glyph: "🌊", name: "Wave of water", family: .things, aliases: "ocean sea সমুদ্র ঢেউ")
    ]

    static func results(_ query: String) -> [Self] {
        let terms = query.split(whereSeparator: { $0.isWhitespace }).map(String.init)
        guard !terms.isEmpty else { return all }
        return all.filter { entry in
            let words = [entry.glyph, entry.name, entry.family.rawValue, entry.aliases].joined(separator: " ")
            return terms.allSatisfy { words.localizedCaseInsensitiveContains($0) }
        }
    }
}

/// No selection history, remote suggestions, or synthetic draft submissions.
struct UpdateEmojiSheet: View {
    let pick: (String) -> Void
    @Environment(\.dismiss) private var dismiss
    @Environment(\.dynamicTypeSize) private var textSize
    @Environment(\.colorSchemeContrast) private var contrast
    @FocusState private var searching: Bool
    @State private var query = ""
    @State private var detent: PresentationDetent = .medium
    @ScaledMetric(relativeTo: .title2) private var cellSize: CGFloat = 48

    var body: some View {
        NavigationStack {
            VStack(spacing: 0) {
                searchField
                    .padding(.horizontal, 16)
                    .padding(.vertical, 8)
                ScrollView {
                    collection
                        .padding(.horizontal, 16)
                        .padding(.vertical, 8)
                }
                .scrollDismissesKeyboard(.interactively)
            }
            .background(PulseSoftSurface.floor)
            .navigationTitle("Emoji")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar { ToolbarItem(placement: .cancellationAction) { Button("Close") { dismiss() } } }
        }
        .presentationDragIndicator(.visible)
        .presentationDetents([.medium, .large], selection: $detent)
        .onChange(of: searching) { _, focused in if focused { detent = .large } }
        .onChange(of: textSize, initial: true) { _, size in if size.isAccessibilitySize { detent = .large } }
    }

    private var searchField: some View {
        HStack(spacing: 8) {
            Image(systemName: "magnifyingglass").foregroundStyle(PulseSoftSurface.quiet).accessibilityHidden(true)
            TextField("Search emoji", text: $query)
                .textFieldStyle(.plain)
                .frame(minHeight: 48)
                .focused($searching)
                .textInputAutocapitalization(.never)
                .autocorrectionDisabled()
                .submitLabel(.done)
                .onSubmit { searching = false }
            if !query.isEmpty {
                Button { query = "" } label: {
                    Image(systemName: "xmark.circle.fill")
                        .frame(minWidth: 44, minHeight: 44)
                        .contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .foregroundStyle(PulseSoftSurface.quiet)
                .accessibilityLabel("Clear search")
            }
        }
        .padding(.leading, 12)
        .padding(.trailing, 4)
        .frame(minHeight: 48)
        .foregroundStyle(PulseSoftSurface.ink)
        .background(PulseSoftSurface.panel, in: RoundedRectangle(cornerRadius: 16, style: .continuous))
        .overlay {
            RoundedRectangle(cornerRadius: 16, style: .continuous)
                .strokeBorder(contrast == .increased ? PulseSoftSurface.strongStroke : PulseSoftSurface.stroke).allowsHitTesting(false).accessibilityHidden(true)
        }
    }

    @ViewBuilder private var collection: some View {
        let found = UpdateEmojiChoice.results(query)
        if found.isEmpty {
            VStack(alignment: .leading, spacing: 8) {
                Text("No matching emoji.").font(.headline).foregroundStyle(PulseSoftSurface.ink)
                Button { query = ""; searching = false } label: {
                    Text("Show all emoji").frame(minHeight: 44).contentShape(Rectangle())
                }.tint(PulseSoftSurface.accent)
            }.frame(maxWidth: .infinity, alignment: .leading)
        } else {
            LazyVStack(alignment: .leading, spacing: 18) {
                ForEach(UpdateEmojiFamily.allCases) { family in
                    let members = found.filter { $0.family == family }
                    if !members.isEmpty {
                        VStack(alignment: .leading, spacing: 4) {
                            Text(family.rawValue)
                                .font(.subheadline.weight(.semibold))
                                .foregroundStyle(PulseSoftSurface.quiet)
                                .accessibilityAddTraits(.isHeader)
                            if textSize.isAccessibilitySize {
                                ForEach(members) { choice in action(choice, labeled: true) }
                            } else {
                                LazyVGrid(columns: [GridItem(.adaptive(minimum: max(48, cellSize)), spacing: 4)], spacing: 4) {
                                    ForEach(members) { choice in action(choice, labeled: false) }
                                }
                            }
                        }
                    }
                }
            }
        }
    }

    private func action(_ choice: UpdateEmojiChoice, labeled: Bool) -> some View {
        Button {
            pick(choice.glyph)
            dismiss()
        } label: {
            HStack(spacing: 12) {
                Text(verbatim: choice.glyph).font(.title)
                if labeled {
                    Text(choice.name).font(.body).foregroundStyle(PulseSoftSurface.ink)
                        .fixedSize(horizontal: false, vertical: true)
                }
            }
            .padding(.vertical, labeled ? 6 : 0)
            .padding(.horizontal, labeled ? 12 : 0)
            .frame(maxWidth: .infinity, minHeight: max(48, cellSize), alignment: labeled ? .leading : .center)
            .contentShape(Rectangle())
        }
        .buttonStyle(UpdateEmojiTileStyle())
        .accessibilityLabel(Text(verbatim: choice.name))
    }
}

private struct UpdateEmojiTileStyle: ButtonStyle {
    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .background(configuration.isPressed ? PulseSoftSurface.selected : PulseSoftSurface.panel,
                        in: RoundedRectangle(cornerRadius: 14, style: .continuous))
    }
}
