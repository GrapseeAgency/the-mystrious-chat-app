package app.pulse.domain.settings

/**
 * A portable allowlist of display/media preferences. No account identifier,
 * messages, media, credentials, locations, permissions or private choices.
 */
data class DevicePreferenceBackup(
    val motion: String,
    val textSize: String,
    val contrast: Boolean,
    val photoDownload: String,
    val photoQuality: String,
) {
    fun validated(): DevicePreferenceBackup {
        require(motion in setOf("standard", "gentle", "still"))
        require(textSize in setOf("system", "larger", "largest"))
        require(photoDownload in setOf("any", "unmetered", "manual"))
        require(photoQuality in setOf("saver", "balanced", "detail"))
        return this
    }
}
