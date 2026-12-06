package app.pulse.android.push

/**
 * Section 6 - cross-gateway push provenance (pure kernel).
 *
 * A push payload stamped with a foreign gateway's origin must not render or
 * act on this device, even when conversation/user ids collide across
 * deployments. The comparison normalizes scheme, host, default port and trailing slash without
 * changing path case. Missing legacy stamps are accepted only by callers that
 * permit unscoped display.
 */
object PushOriginGate {

    fun normalize(origin: String?): String? =
        app.pulse.domain.sync.NotificationGateway.canonical(origin)

    /** True when the stamped origin is present and does not match the
     * configured gateway (including the unconfigured case). */
    fun isForeign(stampedOrigin: String?, configuredOrigin: String?): Boolean {
        if (stampedOrigin == null) return false
        val stamped = normalize(stampedOrigin) ?: return true
        if (configuredOrigin == null) return true
        val configured = normalize(configuredOrigin) ?: return true
        return stamped != configured
    }
}
