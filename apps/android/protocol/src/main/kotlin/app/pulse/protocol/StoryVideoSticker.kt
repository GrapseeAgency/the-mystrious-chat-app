package app.pulse.protocol

/** Video placement keys are part of the signed publication, not an app-local preference. */
object StoryVideoSticker {
    val placements = listOf("top-left", "top-right", "center", "bottom-left", "bottom-right")
    private val designs = setOf("star", "heart", "moon")

    fun style(sticker: String, placement: String? = null): String {
        if (sticker !in designs) return "none"
        return if (placement != null && placement != "top-right" && placement in placements)
            "$sticker:$placement" else sticker
    }

    fun design(style: String?): String = style.orEmpty().substringBefore(':').takeIf { it in designs } ?: "none"
    fun placement(style: String?): String = style.orEmpty().substringAfter(':', "")
        .takeIf { it in placements } ?: "top-right"
}
