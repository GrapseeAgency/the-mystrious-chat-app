package app.pulse.core.presence

import android.os.SystemClock

/** An in-process monotonic stamp, not an input log. Never retains key or touch data. */
object AnuxeveForegroundActivity {
    private const val IDLE_AFTER_MS = 75_000L
    private data class Visit(val token: Any, val lastInteraction: Long)
    @Volatile private var current: Visit? = null

    @Synchronized fun resume(token: Any) {
        current = Visit(token, SystemClock.elapsedRealtime())
    }

    @Synchronized fun interact(token: Any) {
        if (current?.token === token) current = Visit(token, SystemClock.elapsedRealtime())
    }

    @Synchronized fun pause(token: Any) {
        if (current?.token === token) current = null
    }

    fun canRenewPresence(playingProfileAudio: Boolean): Boolean {
        val visit = current ?: return false
        return playingProfileAudio || SystemClock.elapsedRealtime() - visit.lastInteraction < IDLE_AFTER_MS
    }
}
