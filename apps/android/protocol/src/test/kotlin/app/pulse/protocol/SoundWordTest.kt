package app.pulse.protocol

import org.junit.jupiter.api.Assertions.*
import org.junit.jupiter.api.Test

class SoundWordTest {
    @Test fun preserveTextPlayEveryWordAndUseLocalCues() {
        val body = "  “SEA!”  বৃষ্টি।\n🐦\twind love 🔔 dream 🫶"
        val score = SoundWord.score(body)
        assertEquals(listOf("“SEA!”", "বৃষ্টি।", "🐦", "wind", "love", "🔔", "dream", "🫶"),
            score.map { body.substring(it.start, it.end) })
        assertEquals(listOf("sea", "rain", "bird", "wind", "heart", "bell"), score.take(6).map { it.clip })
        assertTrue(score.drop(6).all { it.clip.matches(Regex("note[0-4]")) })
        assertTrue(SoundWord.score(" \t\n").isEmpty())
        assertEquals(score, SoundWord.score(body))
    }

    @Test fun bindOnlySingleFieldInteractiveReceipts() {
        for (name in listOf("soundword", "emoji_pop")) {
            val payload = """{"effect":"$name"}"""
            assertEquals(name, PulseWave7Logic.receiptBoundEffect(payload))
            assertEquals(name, PulseWave7Logic.declaredInteraction("TEXT", payload))
            assertNull(PulseWave7Logic.receiptBoundEffect("""{"effect":"$name","audioPath":"https://example.invalid"}"""))
        }
        assertEquals(12, PulseWave7Logic.popEmoji.distinct().size)
        assertFalse("❤️ plus text" in PulseWave7Logic.popEmoji)
    }
}
