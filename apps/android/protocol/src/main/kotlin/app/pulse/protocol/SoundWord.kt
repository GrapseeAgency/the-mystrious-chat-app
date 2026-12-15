package app.pulse.protocol

/** UTF-16 offsets refer to the original body: no reflow through joined or normalized words. */
object SoundWord {
    data class Cue(val start: Int, val end: Int, val clip: String)

    private fun clip(word: String): String {
        val key = word.trim { it in ".,!?;:\"'“”‘’।…()[]{}—-،؟" }.lowercase()
        return when (key) {
            "sea", "ocean", "wave", "waves", "beach", "water", "সমুদ্র", "সাগর", "ঢেউ", "জল", "পানি", "🌊" -> "sea"
            "rain", "rainy", "drizzle", "storm", "বৃষ্টি", "বৃষ্টির", "ঝড়", "🌧️", "☔" -> "rain"
            "wind", "breeze", "windy", "হাওয়া", "বাতাস", "🍃" -> "wind"
            "bird", "birds", "song", "morning", "পাখি", "পাখির", "ভোর", "🐦" -> "bird"
            "heart", "love", "heartbeat", "ভালোবাসি", "ভালোবাসা", "হৃদয়", "♥", "❤️", "💕" -> "heart"
            "bell", "star", "stars", "moon", "ঘণ্টা", "তারা", "চাঁদ", "⭐", "✨", "🔔" -> "bell"
            "fire", "embers", "ember", "flame", "আগুন", "অঙ্গার", "শিখা", "🔥" -> "ember"
            "thunder", "lightning", "rumble", "বজ্র", "বজ্রপাত", "বিদ্যুৎ", "⛈️" -> "thunder"
            "footstep", "footsteps", "step", "steps", "পদধ্বনি", "পদক্ষেপ", "👣" -> "steps"
            "glass", "crystal", "chime", "কাচ", "স্ফটিক", "ঝংকার" -> "glass"
            else -> "note" + key.fold(0) { index, ch -> (index * 3 + ch.code) % 5 }
        }
    }

    fun score(body: String): List<Cue> = buildList {
        var start = 0
        while (start < body.length) {
            if (body[start].isWhitespace()) { start++; continue }
            var end = start + 1
            while (end < body.length && !body[end].isWhitespace()) end++
            add(Cue(start, end, clip(body.substring(start, end))))
            start = end
        }
    }
}
