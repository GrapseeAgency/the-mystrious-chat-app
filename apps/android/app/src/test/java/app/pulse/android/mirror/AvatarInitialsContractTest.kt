package app.pulse.android.mirror

import app.pulse.ui.initialsOf
import org.junit.Assert.assertEquals
import org.junit.Test

class AvatarInitialsContractTest {
    @Test fun sharedAndMirrorDisplayTheSameWholeInitials() {
        val cases = listOf(
            "" to "?",
            " \t\u0085\u202F\u3000" to "?",
            "x" to "X",
            "hare" to "HA",
            "Ada Byron Lovelace" to "AL",
            "Q\u0085Middle\u00A0R" to "QR",
            "i ı" to "II",
            "ßine Adler" to "ßA",
            "e\u0301loise Roux" to "E\u0301R",
            "নূর কাব্য" to "নূকা",
            "هَدَى بن زَيْد" to "هَزَ",
            "\u2067ليلى\u2069 حسن" to "لح",
            "\u200F\u2067\u2069" to "?",
            "𐐨x نور" to "𐐀ن",
            "👩🏾‍🚀 Noor" to "👩🏾‍🚀N",
            "👨‍👩‍👧‍👦🌙sun" to "👨‍👩‍👧‍👦🌙",
            "🇧🇩🇯🇵🇫🇷" to "🇧🇩🇯🇵",
            "1️⃣ bird" to "1️⃣B",
        )
        for ((input,expected) in cases) {
            assertEquals(expected,initialsOf(input))
            assertEquals(expected,MirrorArt.initials(input))
        }
        // A lone broken UTF-16 fragment from a legacy source is not an initial.
        assertEquals("?",initialsOf("\uD83D"))
    }
}
