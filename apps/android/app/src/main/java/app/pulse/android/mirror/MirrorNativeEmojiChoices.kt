package app.pulse.android.mirror

/** Small, useful offline palette drawn by Android. No optional assets or network. */
internal object MirrorNativeEmojiChoices {
    data class Choice(val emoji: String, val label: String, val aliases: String = "")
    data class Group(val name: String, val choices: List<Choice>)

    val groups = listOf(
        Group("Faces", listOf(
            Choice("😀", "Grinning face", "হাসি smile happy"),
            Choice("😂", "Tears of joy", "হাসি laugh funny"),
            Choice("😊", "Smiling face", "হাসি খুশি smile"),
            Choice("😍", "Heart eyes", "মুগ্ধ ভালোবাসা love"),
            Choice("😢", "Crying face", "কান্না দুঃখ sad"),
            Choice("🤔", "Thinking face", "ভাবনা hmm"),
            Choice("😎", "Sunglasses", "চশমা cool"),
        )),
        Group("Gestures", listOf(
            Choice("👍", "Thumbs up", "সম্মতি পছন্দ yes approve"),
            Choice("👎", "Thumbs down", "অপছন্দ no disapprove"),
            Choice("👋", "Waving hand", "বিদায় হ্যালো hello hi goodbye"),
            Choice("👏", "Clapping hands", "তালি applause"),
            Choice("🙏", "Folded hands", "ধন্যবাদ প্রার্থনা thanks please"),
            Choice("👌", "OK hand", "ঠিক okay"),
            Choice("💪", "Flexed biceps", "শক্তি strong"),
        )),
        Group("Hearts", listOf(
            Choice("❤️", "Red heart", "হৃদয় ভালোবাসা ভালবাসা love"),
            Choice("💙", "Blue heart", "নীল হৃদয়"),
            Choice("💚", "Green heart", "সবুজ হৃদয়"),
            Choice("💛", "Yellow heart", "হলুদ হৃদয়"),
            Choice("💜", "Purple heart", "বেগুনি হৃদয়"),
            Choice("💔", "Broken heart", "হৃদয় ভাঙা heartbreak"),
            Choice("💕", "Two hearts", "হৃদয় প্রেম love"),
        )),
        Group("Everyday", listOf(
            Choice("🎉", "Party popper", "উৎসব অভিনন্দন celebration"),
            Choice("✨", "Sparkles", "ঝিলিক sparkle"),
            Choice("⭐", "Star", "তারা favorite"),
            Choice("🔥", "Fire", "আগুন flame"),
            Choice("☕", "Hot beverage", "কফি চা coffee tea"),
            Choice("🌙", "Crescent moon", "চাঁদ night"),
            Choice("🎵", "Musical note", "গান সুর music"),
        )),
    )
    private val all = groups.flatMap { it.choices }
    private fun glyphKey(value: String) = value.replace("\uFE0F", "")
    private val byGlyph = all.associateBy { glyphKey(it.emoji) }

    fun recent(values: List<String>): List<Choice> =
        values.mapNotNull { byGlyph[glyphKey(it)] }.distinctBy { it.emoji }

    fun search(value: String): List<Choice> {
        val query = value.trim().lowercase()
        if (query.isEmpty()) return emptyList()
        byGlyph[glyphKey(query)]?.let { return listOf(it) }
        val words = query.split(Regex("\\s+"))
        return all.filter { choice ->
            val searchable = choice.label.lowercase() + " " + choice.aliases
            words.all { it in searchable }
        }
    }
}
