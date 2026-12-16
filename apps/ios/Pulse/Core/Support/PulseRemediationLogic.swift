import Foundation

// REM-B - pure logic parity ports (no transport, no UI):
//   • anonAliasFor       - verbatim port of chat-room.tsx anonStableHash /
//                          anonAliasPreview AND the server's messages route
//                          FNV-1a (identical word lists, "Adjective the Animal")
//   • isJumboEmoji       - port of src/lib/pulse-utils.ts isJumboEmoji
//   • MessageTextParser  - port of the chat-room.tsx FORMAT_RE bubble formatter
//   • TtlFilter          - client-side hiding of expired rows (F-MS-19)
//   • PulseSlash         - the 25 web slash commands + applySlash outcome parser
//   • PulseStamps        - the 5 stamp packs (kind:"sticker" payload, stamp ids)
public enum PulseRemediationLogic {

    // F-MS-17 - deterministic incognito alias

    /// Server word lists (messages/route.ts:38-39) - order is load-bearing.
    static let anonAdjectives = ["Swift", "Quiet", "Neon", "Ember", "Frost", "Lucky", "Cosmic", "Silent"]
    static let anonAnimals = ["Falcon", "Otter", "Panda", "Wolf", "Comet", "Tiger", "Raven", "Fox"]

    /// Stable 32-bit FNV-1a string hash. JS parity: `charCodeAt` walks UTF-16
    /// code units, `Math.imul` is 32-bit truncating multiply, `>>> 0` widens
    /// to unsigned - so iterate `utf16` and mask to UInt32.
    public static func fnv1a(_ value: String) -> UInt32 {
        var hash: UInt32 = 0x811c_9dc5
        for unit in value.utf16 {
            hash ^= UInt32(unit)
            hash = hash &* 0x0100_0193
        }
        return hash
    }

    /// "Adjective the Animal" - client mirror of the server's deterministic
    /// incognito alias so the OPTIMISTIC bubble already shows the exact alias
    /// the server will store (web anonAliasPreview parity). Key is
    /// "userId:conversationId".
    public static func anonAlias(viewerId: String, conversationId: String) -> String {
        let hash = fnv1a("\(viewerId):\(conversationId)")
        let adjective = anonAdjectives[Int(hash % UInt32(anonAdjectives.count))]
        let animal = anonAnimals[Int(hash / UInt32(anonAdjectives.count) % UInt32(anonAnimals.count))]
        return "\(adjective) the \(animal)"
    }

    // F-MS-03 - jumbo emoji (pulse-utils.ts)

    /// Port of the web JUMBO_EMOJI_RE check: ≤24 UTF-16 units (JS .length),
    /// every code point is pictographic / emoji-component / whitespace /
    /// ZWJ / VS16, and at least one real pictograph. ICU supports both
    /// Extended_Pictographic and Emoji_Component binary properties; the
    /// conservative scalar fallback covers exotic runtimes honestly.
    public static func isJumboEmoji(_ content: String) -> Bool {
        let trimmed = content.trimmingCharacters(in: .whitespacesAndNewlines)
        if trimmed.isEmpty || trimmed.utf16.count > 24 { return false }
        if let match = jumboRegex.firstMatch(
            in: trimmed,
            range: NSRange(trimmed.startIndex..., in: trimmed),
        ) {
            // The web's final /\p{Extended_Pictographic}/u check - folded in
            // by requiring the whole-string scan to contain a pictograph.
            return match.range.length > 0 && jumboRegexPictograph.firstMatch(
                in: trimmed,
                range: NSRange(trimmed.startIndex..., in: trimmed),
            ) != nil
        }
        return false
    }

    /// Whole-string jumbo gate (web JUMBO_EMOJI_RE verbatim).
    private static let jumboRegex = try! NSRegularExpression(
        pattern: #"^(?:\p{Extended_Pictographic}|\p{Emoji_Component}|\s|\u200d|\ufe0f){1,9}$"#,
    )
    private static let jumboRegexPictograph = try! NSRegularExpression(
        pattern: #"\p{Extended_Pictographic}"#,
    )

    // F-MS-19 - expired-row filter

    /// Rows with a non-nil expiresAt in the past never render (web parity:
    /// the TTL sweep deletes server-side, the client hides until then).
    public static func isAlive(_ expiresAtIso: String?, now: Date = Date()) -> Bool {
        guard let deadline = expiryEpoch(expiresAtIso) else { return true }
        return deadline > now.timeIntervalSince1970
    }

    /// SQL and UI share the same policy: malformed is already unavailable.
    /// Use a finite sentinel so SQLite can bind it without NaN/infinity rules.
    static func expiryEpoch(_ raw: String?) -> TimeInterval? {
        guard let raw else { return nil }
        return PulseFormat.date(raw)?.timeIntervalSince1970 ?? -Double.greatestFiniteMagnitude
    }

    public static func threadRootAvailable(_ root: WireChatMessage, roomId: String, rootId: String, now: Date = Date()) -> Bool {
        guard !root.id.hasPrefix("local_"), root.id == rootId, root.conversationId == roomId,
              root.parentId == nil, root.deletedAt == nil else { return false }
        if let expires = root.expiresAt { return PulseFormat.date(expires).map { $0 > now } ?? false }
        return true
    }

    public static func isVisiblePreview(_ message: WireChatMessage, now: Date = Date()) -> Bool {
        guard message.deletedAt == nil, message.viewOnce != true else { return false }
        if let expires = message.expiresAt { return PulseFormat.date(expires).map { $0 > now } ?? false }
        return true
    }

    // F-MS-02 - bubble text formatting

    public enum TextSegment: Equatable {
        case plain(String)
        case pre(String)
        case code(String)
        case bold(String)
        case underline(String)
        case strike(String)
        case spoiler(String)
        case italic(String)
    }

    /// Port of the web FORMAT_RE (chat-room.tsx:6586) - multi-char tokens
    /// first so ** wins over *, pre/code span newlines, the rest don't.
    /// Group order: 1 pre · 2 code · 3 **bold** · 4 __underline__ ·
    /// 5 ~~strike~~ · 6 ||spoiler|| · 7 *bold* · 8 _italic_ · 9 ~strike~.
    static let formatRegex = try! NSRegularExpression(
        pattern: #"```([\s\S]+?)```|`([^`\n]+)`|\*\*([^*\n]+?)\*\*|__([^_\n]+?)__|~~([^~\n]+?)~~|\|\|([^|\n]+?)\|\||\*([^*\n]+?)\*|_([^_\n]+?)_|~([^~\n]+?)~"#,
    )

    /// Non-overlapping, left-to-right scan with plain gaps between matches
    /// (JS matchAll(/…/g) parity).
    public static func parseText(_ content: String) -> [TextSegment] {
        var segments: [TextSegment] = []
        let ns = content as NSString
        let matches = formatRegex.matches(in: content, range: NSRange(location: 0, length: ns.length))
        var cursor = 0
        for match in matches {
            if match.range.location > cursor {
                segments.append(.plain(ns.substring(with: NSRange(location: cursor, length: match.range.location - cursor))))
            }
            func group(_ index: Int) -> String? {
                guard index < match.numberOfRanges, let range = Range(match.range(at: index), in: content) else { return nil }
                return String(content[range])
            }
            if let v = group(1) { segments.append(.pre(v)) }
            else if let v = group(2) { segments.append(.code(v)) }
            else if let v = group(3) { segments.append(.bold(v)) }
            else if let v = group(4) { segments.append(.underline(v)) }
            else if let v = group(5) { segments.append(.strike(v)) }
            else if let v = group(6) { segments.append(.spoiler(v)) }
            else if let v = group(7) { segments.append(.bold(v)) }
            else if let v = group(8) { segments.append(.italic(v)) }
            else if let v = group(9) { segments.append(.strike(v)) }
            cursor = match.range.location + match.range.length
        }
        if cursor < ns.length {
            segments.append(.plain(ns.substring(from: cursor)))
        }
        return segments
    }

    // F-MS-22 - slash commands (web PULSE_SLASH_COMMANDS verbatim)

    public struct SlashCommand: Equatable, Identifiable {
        public var id: String { cmd }
        public let cmd: String
        public let args: String
        public let help: String
    }

    public static let slashCommands: [SlashCommand] = [
        .init(cmd: "/me", args: "<action>", help: "Send an italic action line"),
        .init(cmd: "/shrug", args: "[text]", help: "Append ¯\\_(ツ)_/¯"),
        .init(cmd: "/tableflip", args: "[text]", help: "Append (╯°□°）╯︵ ┻━┻"),
        .init(cmd: "/unflip", args: "[text]", help: "Prefix ┬─┬ ノ( ゜-゜ノ"),
        .init(cmd: "/roll", args: "[AdM]", help: "Roll dice, e.g. /roll 2d6"),
        .init(cmd: "/poll", args: "", help: "Open the live-poll builder"),
        .init(cmd: "/schedule", args: "", help: "Schedule this message for later"),
        .init(cmd: "/remind", args: "<message> in <time>", help: "Set a reminder on your next message"),
        .init(cmd: "/recap", args: "", help: "AI summary of the recent chat"),
        .init(cmd: "/sticker", args: "", help: "Open the stamp packs"),
        .init(cmd: "/location", args: "", help: "Share a live map pin"),
        .init(cmd: "/whiteboard", args: "", help: "Open the shared whiteboard"),
        .init(cmd: "/redpacket", args: "", help: "Send a red packet (coins)"),
        .init(cmd: "/game", args: "", help: "Start tic-tac-toe in this chat"),
        .init(cmd: "/kanban", args: "", help: "Open the group board"),
        .init(cmd: "/events", args: "", help: "Group events with RSVP"),
        .init(cmd: "/topic", args: "<name>", help: "Create a topic and file here"),
        .init(cmd: "/stage", args: "", help: "Open the live stage room"),
        .init(cmd: "/space", args: "", help: "Open the spatial space"),
        .init(cmd: "/tournament", args: "", help: "Start a group tournament"),
        .init(cmd: "/effects confetti", args: "[text]", help: "Send with a confetti blast"),
        .init(cmd: "/effects lasers", args: "[text]", help: "Send with sweeping laser beams"),
        .init(cmd: "/effects echo", args: "[text]", help: "Send with expanding echo rings"),
        .init(cmd: "/effects sparkles", args: "[text]", help: "Send with twinkling sparkles"),
        .init(cmd: "/effects explosive", args: "[text]", help: "Send movable letters"),
        .init(cmd: "/effects soundword", args: "[text]", help: "Preview matching sounds before sending"),
        .init(cmd: "/effects magic", args: "[text]", help: "Send a visual-only reveal"),
        .init(cmd: "/help", args: "", help: "Show every command"),
    ]

    /// R3-A - web slash-palette fuzzyMatch parity (slash-palette.tsx:127-140):
    /// every needle character (whitespace stripped, case-insensitive) must
    /// appear IN ORDER in the haystack, with total jump distance ≤ 6× the
    /// needle length ("tolerate sloppy typing, keep ranking sane").
    public static func slashFuzzyMatch(haystack: String, needle: String) -> Bool {
        var compact = ""
        for ch in needle.lowercased() where !ch.isWhitespace {
            compact.append(ch)
        }
        if compact.isEmpty { return true }
        let h = Array(haystack.lowercased())
        var cursor = 0
        var gap = 0
        for ch in compact {
            var foundAt: Int? = nil
            var index = cursor
            while index < h.count {
                if h[index] == ch {
                    foundAt = index
                    break
                }
                index += 1
            }
            guard let at = foundAt else { return false }
            gap += at - cursor
            cursor = at + 1
        }
        return gap <= compact.count * 6
    }

    /// applySlash outcome - the send-shaped results the room handles;
    /// sheet/tool commands surface as explicit intents.
    public enum SlashOutcome: Equatable {
        case send(String)
        case effect(name: String, content: String)
        case error(String)
        case sheet(String) // poll | schedule | sticker | location | whiteboard | redpacket | kanban | events | game | stage | space | tournament
        case topic(String)
        case remind(String)
        case recap
        case help
    }

    static let effectNames: Set<String> = ["confetti", "lasers", "echo", "sparkles", "explosive", "magic", PulseEmojiBurstStyle.wire, "whisperline", "soundword", "emoji_pop"]
    /// R21-a bot commands pass through as plain messages (server answers).
    static let botCommands: Set<String> = ["math", "flip", "8ball", "rps", "dice", "time", "wallet"]

    static func isEffectCommand(_ input: String) -> Bool {
        input.split(maxSplits: 1, whereSeparator: \.isWhitespace).first?.lowercased() == "/effects"
    }

    /// Port of the web applySlash - leading-slash parsing into real content
    /// or UI actions. Non-slash input is returned as `.send` verbatim; a
    /// leading token that is not a \w+ word (like the web's `^\/(\w+)…`
    /// regex) also falls through to `.send`.
    public static func applySlash(_ rawInput: String, privateChat: Bool = false) -> SlashOutcome {
        func sendBody(_ text: String) -> SlashOutcome {
            guard text.utf16.count <= 2000 else { return .error("The command result exceeds 2000 characters. Your draft is unchanged.") }
            return .send(text)
        }
        let input = rawInput.trimmingCharacters(in: .whitespacesAndNewlines)
        guard input.hasPrefix("/") else { return sendBody(input) }
        if isEffectCommand(input) {
            let parts = input.split(maxSplits: 2, whereSeparator: \.isWhitespace)
            let name = parts.dropFirst().first?.lowercased() ?? ""
            if name == "whisperline", !privateChat {
                return .error("Whisperline is only for private chats.")
            }
            guard effectNames.contains(name), name != "emoji_pop", name != PulseEmojiBurstStyle.wire else {
                return .error("Try /effects explosive, magic or soundword followed by your message.")
            }
            let text = parts.count > 2 ? String(parts[2]).trimmingCharacters(in: .whitespacesAndNewlines) : ""
            return .effect(name: name, content: text)
        }
        let body = String(input.dropFirst())
        let parts = body.split(separator: " ", maxSplits: 1, omittingEmptySubsequences: false)
        let word = parts.first.map(String.init)?.lowercased() ?? ""
        guard !word.isEmpty, word.allSatisfy({ $0.isLetter || $0.isNumber || $0 == "_" }) else {
            return sendBody(input)
        }
        let rest = parts.count > 1 ? String(parts[1]) : ""
        let arg = rest.trimmingCharacters(in: .whitespacesAndNewlines)
        switch word {
        case "me":
            if arg.isEmpty { return .error("Usage: /me waves hello") }
            return sendBody("_\(arg)_")
        case "shrug":
            return sendBody(arg.isEmpty ? "¯\\_(ツ)_/¯" : "\(arg) ¯\\_(ツ)_/¯")
        case "tableflip":
            return sendBody(arg.isEmpty ? "(╯°□°）╯︵ ┻━┻" : "\(arg) (╯°□°）╯︵ ┻━┻")
        case "unflip":
            return sendBody(arg.isEmpty ? "┬─┬ ノ( ゜-゜ノ" : "┬─┬ ノ( ゜-゜ノ \(arg)")
        case "roll":
            if arg.isEmpty {
                let total = Int.random(in: 1...6)
                return sendBody("Rolled **1d6**: *\(total)*")
            }
            guard let roll = rollDice(arg) else { return .error("Usage: /roll AdM - e.g. /roll 2d6") }
            return sendBody("Rolled **\(arg.lowercased())**: \(roll.rolls.joined(separator: " + ")) = *\(roll.total)*")
        case "poll": return .sheet("poll")
        case "schedule": return .sheet("schedule")
        case "remind": return .remind(rest)
        case "recap": return .recap
        case "sticker": return .sheet("sticker")
        case "location": return .sheet("location")
        case "whiteboard", "redpacket", "kanban", "events", "game", "stage", "space", "tournament":
            return .sheet(word)
        case "topic":
            if arg.isEmpty { return .error("Usage: /topic Design") }
            return .topic(arg)
        case "help": return .help
        default:
            if botCommands.contains(word) { return sendBody(input) }
            return .error("Unknown command \"/\(word)\" - try /help")
        }
    }

    /// "AdM" dice spec - web rollDice parity (1..100 dice, 2..1000 sides).
    public static func rollDice(_ spec: String) -> (rolls: [String], total: Int)? {
        let trimmed = spec.trimmingCharacters(in: .whitespaces).lowercased()
        guard let m = diceRegex.firstMatch(in: trimmed, range: NSRange(trimmed.startIndex..., in: trimmed)),
              m.numberOfRanges >= 3,
              let countRange = Range(m.range(at: 1), in: trimmed),
              let sidesRange = Range(m.range(at: 2), in: trimmed) else { return nil }
        let count = Int(trimmed[countRange]) ?? 1
        let sides = Int(trimmed[sidesRange]) ?? 0
        guard (1...100).contains(count), (2...1000).contains(sides) else { return nil }
        var rolls: [String] = []
        var total = 0
        for _ in 0..<count {
            let value = Int.random(in: 1...sides)
            rolls.append(String(value))
            total += value
        }
        return (rolls, total)
    }

    private static let diceRegex = try! NSRegularExpression(pattern: #"^(\d{1,3})d(\d{1,4})$"#)

    // F-MS-23 - incoming effect → ParticleBus mapping

    /// Web EFFECT_PARTICLES: confetti→confetti · sparkles→stars ·
    /// R14 5-b - lasers/echo now carry their OWN canvas kinds (web
    /// message-effects.tsx distinct visuals) instead of the generic burst.
    /// Unknown/absent effects → nil (no burst).
    public static func particleKind(forEffect effect: String?) -> String? {
        switch effect {
        case "confetti": return "confetti"
        case "sparkles": return "stars"
        case "lasers": return "lasers"
        case "echo": return "echo"
        default: return nil
        }
    }

    /// payload JSON ({ effect: "…" } on kind "text" rows) → effect name.
    public static func effectOfPayload(_ payload: String?) -> String? {
        guard let payload, payload.utf8.count <= 2048, let data = payload.data(using: .utf8),
              let object = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
              let effect = object["effect"] as? String else { return nil }
        return effectNames.contains(effect) ? effect : nil
    }

    // R1-W2B F-MD-07 - location payload decode (kind "location" rows)

    /// Web LocationPayload parity (location-share.tsx:20-24 + chat-room.tsx
    /// sendLocation L3129-3135): { lat: number, lng: number, label: string }.
    /// The wire payload is a JSON STRING (messages/route.ts L286 stringify);
    /// decode tolerantly - a corrupt payload yields nil (plain-text fallback).
    public static func locationOfPayload(_ payload: String?) -> (lat: Double, lng: Double, label: String)? {
        guard let payload, !payload.isEmpty,
              let data = payload.data(using: .utf8),
              let object = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
              let lat = object["lat"] as? Double,
              let lng = object["lng"] as? Double,
              abs(lat) <= 90, abs(lng) <= 180 else { return nil }
        let label = object["label"] as? String ?? ""
        return (lat: lat, lng: lng, label: label)
    }

    /// Apple Maps deep link for a pin (web uses maps.google.com; native opens
    /// Apple Maps - spec F-MD-07 "Map card tap → platform maps"). Coordinates
    /// formatted with 6-decimal precision; label rides as the `q` when present.
    public static func appleMapsURL(lat: Double, lng: Double, label: String) -> URL? {
        var components = URLComponents(string: "https://maps.apple.com/")
        let trimmed = label.trimmingCharacters(in: .whitespacesAndNewlines)
        var query = "ll=\(lat),\(lng)"
        if !trimmed.isEmpty {
            query += "&q=\(trimmed.addingPercentEncoding(withAllowedCharacters: .urlQueryAllowed) ?? trimmed)"
        }
        components?.query = query
        return components?.url
    }

    /// Human coordinate line under the pin (web LocationBubble coordText
    /// parity - location-share.tsx:54): "12.3456° N, 45.6789° W".
    public static func coordinateText(lat: Double, lng: Double) -> String {
        func component(_ value: Double, positive: String, negative: String) -> String {
            "\(String(format: "%.4f", abs(value)))° \(value >= 0 ? positive : negative)"
        }
        return "\(component(lat, positive: "N", negative: "S")), \(component(lng, positive: "E", negative: "W"))"
    }

    // R19-b - stamp packs (web sticker-picker.tsx STAMP_PACKS 1:1). Badges
    // are SF Symbol names; items are STAMP IDS (PulseStampId domain); the
    // gradient pair is the pack tile wash (hex, resolved by the sheet).

    public struct StampPack: Equatable, Identifiable {
        public var id: String { name }
        public let name: String
        /// SF Symbol name rendered as the pack badge (never an emoji).
        public let badge: String
        /// Tile gradient endpoints (web tailwind from/to pairs).
        public let gradientFrom: String
        public let gradientTo: String
        public let items: [PulseStampId]
    }

    public static let stampPacks: [StampPack] = [
        .init(name: "Signal", badge: "bolt.fill", gradientFrom: "#34d399", gradientTo: "#14b8a6",
              items: [.bolt, .flame, .sparkles, .rocket, .target, .star]),
        .init(name: "Celebrate", badge: "heart.fill", gradientFrom: "#fb7185", gradientTo: "#ec4899",
              items: [.trophy, .crown, .gift, .cake, .music, .heart]),
        .init(name: "Create", badge: "face.smiling.fill", gradientFrom: "#fbbf24", gradientTo: "#f97316",
              items: [.palette, .camera, .mic, .gamepad, .brain, .drama]),
        .init(name: "Nature", badge: "pawprint.fill", gradientFrom: "#a3e635", gradientTo: "#22c55e",
              items: [.leaf, .moon, .drop, .planet, .coffee, .paw]),
        .init(name: "Marks", badge: "hand.thumbsup.fill", gradientFrom: "#a78bfa", gradientTo: "#e879f9",
              items: [.smile, .pin, .sun, .shield, .key, .thumbsup, .thumbsdown]),
    ]

    /// Tile gradient for a pack name - unknown packs fall back to the
    /// neutral Signal pair (web stickerGradient parity).
    public static func stampGradientPack(named name: String?) -> StampPack {
        stampPacks.first { $0.name == name } ?? stampPacks[0]
    }

    /// Sticker payload decode ({ emoji, pack } JSON string - the payload
    /// key keeps its historical name, the VALUE domain is stamp ids).
    /// Legacy emoji values normalize through the registry; a corrupt or
    /// missing payload yields nil (the bubble degrades to plain text).
    public static func stampOfPayload(_ payload: String?) -> (stamp: PulseStampId, pack: String)? {
        guard let payload, !payload.isEmpty,
              let data = payload.data(using: .utf8),
              let object = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
              let raw = object["emoji"] as? String, !raw.isEmpty else { return nil }
        let pack = object["pack"] as? String ?? "Signal"
        return (stamp: PulseStampId.normalize(raw), pack: pack)
    }
}
