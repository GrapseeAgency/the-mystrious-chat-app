import Foundation

/// Keep ranges in the original text, including all unvoiced spaces and line breaks.
enum SoundWordScore {
    struct Cue {
        let range: Range<String.Index>
        let clip: String
    }

    static func score(_ body: String) -> [Cue] {
        body.split(whereSeparator: \.isWhitespace).map { word in
            Cue(range: word.startIndex..<word.endIndex, clip: clip(for: String(word)))
        }
    }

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
