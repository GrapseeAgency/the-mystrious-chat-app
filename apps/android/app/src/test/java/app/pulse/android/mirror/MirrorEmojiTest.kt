package app.pulse.android.mirror

import org.junit.Assert.*
import org.junit.Before
import org.junit.Test

class MirrorEmojiTest {
    @Before fun load() {
        // Rows in the shape emoji-pack.json carries: id, char, tab, sheet, column, row.
        val e = MirrorEmojiCatalog.Entry::class.java
        fun row(id: String, char: String) = MirrorEmojiCatalog.Entry(id, char, 0, 0, 0, 0)
        MirrorEmojiCatalog.install(
            listOf(
                row("1f600", "😀"), row("2764", "❤️"), row("1f44d", "👍"), row("1f44d-1f3fb", "👍🏻"),
                row("1f469-1f3fb-200d-1f4bb", "👩🏻‍💻"), row("1f469", "👩🏻"), row("1f4bb", "💻"),
                row("1f1e7-1f1e9", "🇧🇩"), row("31-20e3", "1️⃣"), row("a9-fe0f", "©️"), row("a9", "©"),
            ),
            listOf("Smileys"),
            mapOf(
                "1f600" to arrayOf("grinning face", "grinningface", "grinning_face", "face", "mouth", "open", "smile", "fire"),
                "2764" to arrayOf("red heart", "redheart", "red_heart", "love"),
                "1f44d" to arrayOf("thumbs up", "thumbsup", "thumbs_up", "+1", "yes"),
            ),
        )
    }

    @Test fun plainTextStaysWhole() { assertEquals(listOf("hi there"), MirrorEmojiCatalog.split("hi there")) }

    @Test fun singleEmojiAreFoundWithTheirOffsets() {
        val parts = MirrorEmojiCatalog.split("a😀b")
        assertEquals("a", parts[0])
        val run = parts[1] as MirrorEmojiCatalog.Run
        assertEquals("1f600", MirrorEmojiCatalog.entryAt(run.index)!!.id)
        assertEquals(1, run.start); assertEquals(3, run.end)
        assertEquals("b", parts[2])
    }

    @Test fun longestSequenceWinsSoAWomanTechnologistIsNotThreeEmoji() {
        val parts = MirrorEmojiCatalog.split("👩🏻‍💻!")
        assertEquals(2, parts.size)
        assertEquals("1f469-1f3fb-200d-1f4bb", MirrorEmojiCatalog.entryAt((parts[0] as MirrorEmojiCatalog.Run).index)!!.id)
    }

    @Test fun aSkinToneAloneStillMatches() {
        val run = MirrorEmojiCatalog.split("👍🏻")[0] as MirrorEmojiCatalog.Run
        assertEquals("1f44d-1f3fb", MirrorEmojiCatalog.entryAt(run.index)!!.id)
    }

    @Test fun flagsAndKeycapsAreOneEmojiEach() {
        val parts = MirrorEmojiCatalog.split("🇧🇩 1️⃣")
        assertEquals("1f1e7-1f1e9", MirrorEmojiCatalog.entryAt((parts[0] as MirrorEmojiCatalog.Run).index)!!.id)
        assertEquals(" ", parts[1])
        assertEquals("31-20e3", MirrorEmojiCatalog.entryAt((parts[2] as MirrorEmojiCatalog.Run).index)!!.id)
    }

    @Test fun theVariationMarkIsOptionalWhenTyping() {
        assertEquals("2764", MirrorEmojiCatalog.entryAt(MirrorEmojiCatalog.indexOf("❤"))!!.id)
        assertEquals("2764", MirrorEmojiCatalog.entryAt(MirrorEmojiCatalog.indexOf("❤️"))!!.id)
        assertEquals("1f600", MirrorEmojiCatalog.entryAt(MirrorEmojiCatalog.indexOf("😀"))!!.id)
    }

    @Test fun unknownCharactersAreLeftAlone() {
        assertEquals(listOf("abc ☺ x"), MirrorEmojiCatalog.split("abc ☺ x"))
        assertEquals(-1, MirrorEmojiCatalog.indexOf("x"))
        assertEquals(-1, MirrorEmojiCatalog.indexOf("😀😀"))
    }

    @Test fun adjacentEmojiSplitSeparately() {
        val parts = MirrorEmojiCatalog.split("😀❤️😀")
        assertEquals(3, parts.size)
        // "❤️" is the heart plus its variation mark, so the next emoji starts at 4.
        assertEquals(4, (parts[2] as MirrorEmojiCatalog.Run).start)
    }

    @Test fun onlyEmojiMessagesAreDetected() {
        assertTrue(MirrorEmojiCatalog.isOnlyEmoji("😀"))
        assertTrue(MirrorEmojiCatalog.isOnlyEmoji("😀 ❤️ 👍"))
        assertFalse(MirrorEmojiCatalog.isOnlyEmoji("😀 hi"))
        assertFalse(MirrorEmojiCatalog.isOnlyEmoji("hi"))
        assertFalse(MirrorEmojiCatalog.isOnlyEmoji(""))
    }

    @Test fun searchRanksTheNameOverKeywords() {
        assertEquals("1f600", MirrorEmojiCatalog.entryAt(MirrorEmojiCatalog.search("fire").first())!!.id)
        assertEquals("1f44d", MirrorEmojiCatalog.entryAt(MirrorEmojiCatalog.search("thumbsup").first())!!.id)
        assertEquals("1f44d", MirrorEmojiCatalog.entryAt(MirrorEmojiCatalog.search("thumbs up").first())!!.id)
        assertEquals("1f600", MirrorEmojiCatalog.entryAt(MirrorEmojiCatalog.search("FACE").first())!!.id)
        assertTrue(MirrorEmojiCatalog.search("zzzz").isEmpty())
        assertTrue(MirrorEmojiCatalog.search("  ").isEmpty())
        assertEquals("1f44d", MirrorEmojiCatalog.entryAt(MirrorEmojiCatalog.search("👍").first())!!.id)
    }

    @Test fun pickerListsRecentsThenCategories() {
        val rows = MirrorEmojiCatalog.browsing(listOf(2, 1))
        assertEquals("Recent", (rows[0] as MirrorEmojiCatalog.Header).title)
        assertEquals(2, rows[1]); assertEquals(1, rows[2])
        assertEquals("Smileys", (rows[3] as MirrorEmojiCatalog.Header).title)
        assertEquals(11, rows.size - 4)
    }

    @Test fun androidDefaultPaletteWorksWithoutAnArtworkCatalog() {
        val groups = MirrorNativeEmojiChoices.groups
        val all = groups.flatMap { it.choices }
        assertEquals(listOf("Faces", "Gestures", "Hearts", "Everyday"), groups.map { it.name })
        assertEquals(28, all.size)
        assertEquals(all.size, all.map { it.emoji }.distinct().size)
        assertTrue(all.all { it.label.isNotBlank() })
    }

    @Test fun nativeFallbackSearchAcceptsBanglaEnglishAndAnExactEmoji() {
        assertEquals("😀", MirrorNativeEmojiChoices.search("GRINNING face").single().emoji)
        assertTrue(MirrorNativeEmojiChoices.search("ভালোবাসা").any { it.emoji == "❤️" })
        assertEquals("❤️", MirrorNativeEmojiChoices.search("❤").single().emoji)
        assertEquals("👍", MirrorNativeEmojiChoices.search("thumbs up").single().emoji)
        assertTrue(MirrorNativeEmojiChoices.search("missing-symbol").isEmpty())
        assertTrue(MirrorNativeEmojiChoices.search("  ").isEmpty())
    }

    @Test fun nativeFallbackRecentsExcludeUnknownsDeduplicateAndKeepUnicode() {
        val recents = MirrorNativeEmojiChoices.recent(listOf("❤", "not emoji", "👋", "❤️", "😀"))
        assertEquals(listOf("❤️", "👋", "😀"), recents.map { it.emoji })
        assertEquals("বাংলা❤️!" to 7, mirrorInsertEmoji("বাংলা!", 5, recents.first().emoji))
    }

    @Test fun emojiGoInAtTheCaretWithoutSplittingAPair() {
        assertEquals("ab😀c" to 4, mirrorInsertEmoji("abc", 2, "😀"))
        assertEquals("😀abc" to 2, mirrorInsertEmoji("abc", 0, "😀"))
        assertEquals("abc😀" to 5, mirrorInsertEmoji("abc", 99, "😀"))
        // Inside 😀 (between its two halves): back up to the start of the pair.
        assertEquals("x😀😀y" to 3, mirrorInsertEmoji("x😀y", 2, "😀"))
    }
}
