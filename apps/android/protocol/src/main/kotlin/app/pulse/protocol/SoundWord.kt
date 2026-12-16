package app.pulse.protocol

import java.text.Normalizer
import java.util.Locale

/** UTF-16 offsets refer to the original body: no reflow through joined or normalized words. */
object SoundWord {
    data class Cue(val start: Int, val end: Int, val clip: String)

    private val foleyTokens = Regex("""[\p{L}\p{N}][\p{L}\p{N}\p{M}\u200C\u200D]*(?:['’][\p{L}\p{N}][\p{L}\p{N}\p{M}\u200C\u200D]*)*|\p{So}[\p{M}\p{Sk}]*(?:\u200D\p{So}[\p{M}\p{Sk}]*)*""")

    private fun foleyKey(token: String): String =
        Normalizer.normalize(token, Normalizer.Form.NFC).lowercase(Locale.ROOT)
            .replace("\uFE0E", "").replace("\uFE0F", "")

    private val foleyAliases = buildMap<String, String> {
        fun add(clip: String, aliases: String) {
            // Each semantic cue has its own physical Foley sample. Keep the earlier
            // Word tones playback on the original unprefixed resources.
            aliases.split(' ').forEach { put(foleyKey(it), "foley_$clip") }
        }
        add("sea", "sea ocean oceans wave waves beach beaches seawater সমুদ্র সমুদ্রে সমুদ্রের সাগর সাগরে সাগরের ঢেউ ঢেউয়ের shomudro somudro sagor shagor dheu 🌊")
        add("rain", "rain rains rainy raining rained raindrop raindrops drizzle drizzling বৃষ্টি বৃষ্টির বৃষ্টিতে brishti bristi 🌧 ☔")
        add("wind", "wind winds windy breeze breezes gust gusts হাওয়া হাওয়ায় বাতাস বাতাসে hawa batas batash 🍃")
        add("bird", "bird birds birdsong পাখি পাখির পাখিরা pakhi 🐦")
        add("heart", "heart hearts heartbeat heartbeats love ভালোবাসি ভালোবাসা হৃদয় হৃদয়ের hridoy ♥ ❤ 💕")
        add("bell", "bell bells doorbell doorbells ঘণ্টা ঘণ্টার ghonta 🔔")
        add("ember", "fire fires ember embers flame flames আগুন আগুনের অঙ্গার শিখা agun 🔥")
        add("thunder", "thunder thunders thunderstorm thunderstorms lightning বজ্র বজ্রপাত বিদ্যুৎ bojro ⛈ ⚡")
        add("steps", "footstep footsteps step steps tread পদধ্বনি পদক্ষেপ পদশব্দ 👣")
        add("glass", "glass crystal chime chimes কাচ কাঁচ স্ফটিক ঝংকার")
    }

    /** The original script stays intact. Only recognized full tokens add a sound. */
    fun foleyScore(body: String): List<Cue> = foleyTokens.findAll(body).mapNotNull { token ->
        val key = foleyKey(token.value)
        val sound = foleyAliases[key] ?: if (key.endsWith("'s") || key.endsWith("’s")) {
            foleyAliases[key.dropLast(2)]
        } else null
        sound?.let { Cue(token.range.first, token.range.last + 1, it) }
    }.toList()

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
