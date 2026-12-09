package app.pulse.domain.repository

import app.pulse.protocol.ProfileTreeConsent
import app.pulse.protocol.ProfileTreeFrame

// Short-lived foreground handle to one signed account and one profile. Nothing implicitly enrolls.
interface ProfileTreeAccess : AutoCloseable {
    suspend fun reviewConsent(): ProfileTreeConsent
    // Requires the exact latest review issued by this handle and a deliberate user choice.
    suspend fun applyUserChoice(review: ProfileTreeConsent, active: Boolean): ProfileTreeConsent
    suspend fun refreshFrame()
    // Consult at draw time. A retained result is not authorization for a future frame.
    fun currentFrame(): ProfileTreeFrame?
    // On subject/access/foreground change, invalidate immediately, before starting a new read.
    fun invalidate()
    override fun close()
}
