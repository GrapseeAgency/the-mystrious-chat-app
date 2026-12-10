package app.pulse.domain.repository

import app.pulse.protocol.ProfileTreeConsent
import app.pulse.protocol.ProfileTreeFrame
import kotlinx.coroutines.flow.StateFlow

enum class ProfileTreeResidentChange { Accepted, Removed }

// Short-lived foreground handle to one signed account and one profile. Nothing implicitly enrolls.
interface ProfileTreeAccess : AutoCloseable {
    suspend fun reviewConsent(): ProfileTreeConsent
    // Requires the exact latest review issued by this handle and a deliberate user choice.
    suspend fun applyUserChoice(review: ProfileTreeConsent, active: Boolean): ProfileTreeConsent
    suspend fun refreshFrame()
    // Deliberately separate from an ordinary refresh. Unsupported or unreleased clients do nothing.
    suspend fun reviewResidentChange(): Boolean = false
    // One shot, only after a first-commit POST and a separately authorized replacement frame.
    fun takeResidentChange(): ProfileTreeResidentChange? = null
    // Consult at draw time. A retained result is not authorization for a future frame.
    fun currentFrame(): ProfileTreeFrame?
    // Optional, read-only lifetime for the exact installed frame. True -> false only, including compatible
    // replacements and a withdrawal from another handle. Null means no retained or deferred presentation.
    fun currentFrameLifetime(): StateFlow<Boolean>? = null
    // On subject/access/foreground change, invalidate immediately, before starting a new read.
    fun invalidate()
    override fun close()
}
