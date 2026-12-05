package app.pulse.domain.notify

enum class MessageSoundPack(val id: String, val title: String) {
    SYSTEM("system", "System"), WOODLAND("woodland", "Woodland"), RAINDROP("raindrop", "Raindrop");

    companion object {
        fun read(id: String?) = entries.firstOrNull { it.id == id } ?: SYSTEM
    }
}

enum class MessageVibration(val id: String, val title: String) {
    SINGLE("single", "Single"), DOUBLE("double", "Double"), GENTLE("gentle", "Gentle");

    // Initial delay is zero; there is no repeat or device-specific effect primitive.
    fun waveform(): LongArray = when (this) {
        SINGLE -> longArrayOf(0, 180)
        DOUBLE -> longArrayOf(0, 95, 90, 95)
        GENTLE -> longArrayOf(0, 55)
    }

    companion object {
        fun read(id: String?) = entries.firstOrNull { it.id == id } ?: SINGLE
    }
}

data class MessageAlertStyle(
    val sound: MessageSoundPack = MessageSoundPack.SYSTEM,
    val vibration: MessageVibration = MessageVibration.SINGLE,
)
