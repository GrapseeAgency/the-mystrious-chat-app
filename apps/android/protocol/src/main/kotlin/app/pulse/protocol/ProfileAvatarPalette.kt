package app.pulse.protocol

/** The avatar choices shared by protected signup and native profile edit. */
object ProfileAvatarPalette {
    val choices: Map<String, String> = linkedMapOf(
        "emerald" to "#2f9c78", "rose" to "#d46c85", "amber" to "#c88f43", "violet" to "#9277c9",
        "teal" to "#408e8c", "orange" to "#d37b4b", "pink" to "#d581b3", "cyan" to "#4e9da9",
    )

    fun selectedName(value: String?): String? =
        choices.entries.firstOrNull { it.key.equals(value, true) || it.value.equals(value, true) }?.key
}
