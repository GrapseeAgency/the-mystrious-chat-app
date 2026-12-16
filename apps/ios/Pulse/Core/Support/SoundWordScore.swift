import Foundation

/// Keep ranges in the original text, including all unvoiced spaces and line breaks.
enum SoundWordScore {
    struct Cue: Equatable {
        let range: Range<String.Index>
        let clip: String
    }

    // Historical "every word" arrangement is kept as an explicit listener choice.
    static func score(_ body: String) -> [Cue] {
        body.split(whereSeparator: \.isWhitespace).map { word in
            Cue(range: word.startIndex..<word.endIndex, clip: clip(for: String(word)))
        }
    }

    // Same token pattern as the Android score. Consume combining marks and whole
    // symbol/ZWJ runs, but not punctuation between ordinary words. Lookup is
    // normalized without rewriting the original visible text or its range.
    private static let foleyTokens = try? NSRegularExpression(
        pattern: #"[\p{L}\p{N}][\p{L}\p{N}\p{M}\u200C\u200D]*(?:['’][\p{L}\p{N}][\p{L}\p{N}\p{M}\u200C\u200D]*)*|\p{So}[\p{M}\p{Sk}]*(?:\u200D\p{So}[\p{M}\p{Sk}]*)*"#
    )

    static func foleyScore(_ body: String) -> [Cue] {
        guard let foleyTokens else { return [] }
        return foleyTokens.matches(in: body, range: NSRange(body.startIndex..<body.endIndex, in: body)).compactMap { match in
            guard let range = Range(match.range, in: body) else { return nil }
            let key = foleyKey(String(body[range]))
            if let clip = foleyClips[key] { return Cue(range: range, clip: clip) }
            if key.hasSuffix("'s") || key.hasSuffix("’s"),
               let clip = foleyClips[String(key.dropLast(2))] {
                return Cue(range: range, clip: clip)
            }
            return nil
        }
    }

    private static func foleyKey(_ word: String) -> String {
        word.precomposedStringWithCanonicalMapping.lowercased()
            .replacingOccurrences(of: "\u{FE0E}", with: "")
            .replacingOccurrences(of: "\u{FE0F}", with: "")
    }

    /// Words with no honest match stay silent. The Foley clips are bundled
    /// locally; the message contains no speech, upload or remote audio URL.
    private static let foleyClips: [String: String] = {
        let families: [(String, String)] = [
            ("sea", "sea ocean oceans wave waves beach beaches seawater সমুদ্র সমুদ্রে সমুদ্রের সাগর সাগরে সাগরের ঢেউ ঢেউয়ের shomudro somudro sagor shagor dheu 🌊"),
            ("rain", "rain rains rainy raining rained raindrop raindrops drizzle drizzling বৃষ্টি বৃষ্টির বৃষ্টিতে brishti bristi 🌧 ☔"),
            ("wind", "wind winds windy breeze breezes gust gusts হাওয়া হাওয়ায় বাতাস বাতাসে hawa batas batash 🍃"),
            ("bird", "bird birds birdsong পাখি পাখির পাখিরা pakhi 🐦"),
            ("heart", "heart hearts heartbeat heartbeats love ভালোবাসি ভালোবাসা হৃদয় হৃদয়ের hridoy ♥ ❤ 💕"),
            ("bell", "bell bells doorbell doorbells ঘণ্টা ঘণ্টার ghonta 🔔"),
            ("ember", "fire fires ember embers flame flames আগুন আগুনের অঙ্গার শিখা agun 🔥"),
            ("thunder", "thunder thunders thunderstorm thunderstorms lightning বজ্র বজ্রপাত বিদ্যুৎ bojro ⛈ ⚡"),
            ("steps", "footstep footsteps step steps tread পদধ্বনি পদক্ষেপ পদশব্দ 👣"),
            ("glass", "glass crystal chime chimes কাচ কাঁচ স্ফটিক ঝংকার")
        ]
        var result: [String: String] = [:]
        for (clip, aliases) in families {
            let semanticClip = ["sea", "rain", "glass"].contains(clip) ? "foley_\(clip)" : clip
            for alias in aliases.split(separator: " ") { result[foleyKey(String(alias))] = semanticClip }
        }
        return result
    }()

    private static func clip(for word: String) -> String {
        let key = word.trimmingCharacters(in: CharacterSet(charactersIn: ".,!?;:\"'“”‘’।…()[]{}—-،؟")).lowercased()
        switch key {
        case "sea", "ocean", "wave", "waves", "beach", "water", "সমুদ্র", "সাগর", "ঢেউ", "জল", "পানি", "🌊": return "sea"
        case "rain", "rainy", "drizzle", "storm", "বৃষ্টি", "বৃষ্টির", "ঝড়", "🌧️", "☔": return "rain"
        case "wind", "breeze", "windy", "হাওয়া", "বাতাস", "🍃": return "wind"
        case "bird", "birds", "song", "morning", "পাখি", "পাখির", "ভোর", "🐦": return "bird"
        case "heart", "love", "heartbeat", "ভালোবাসি", "ভালোবাসা", "হৃদয়", "♥", "❤️", "💕": return "heart"
        case "bell", "star", "stars", "moon", "ঘণ্টা", "তারা", "চাঁদ", "⭐", "✨", "🔔": return "bell"
        case "fire", "embers", "ember", "flame", "আগুন", "অঙ্গার", "শিখা", "🔥": return "ember"
        case "thunder", "lightning", "rumble", "বজ্র", "বজ্রপাত", "বিদ্যুৎ", "⛈️": return "thunder"
        case "footstep", "footsteps", "step", "steps", "পদধ্বনি", "পদক্ষেপ", "👣": return "steps"
        case "glass", "crystal", "chime", "কাচ", "স্ফটিক", "ঝংকার": return "glass"
        default: return "note" + String(key.utf16.reduce(0) { ($0 * 3 + Int($1)) % 5 })
        }
    }
}
