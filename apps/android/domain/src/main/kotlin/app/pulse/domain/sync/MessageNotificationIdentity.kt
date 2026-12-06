package app.pulse.domain.sync

/** Only scheme and host are case-insensitive. A deployment path is part of the gateway. */
object NotificationGateway {
    fun canonical(raw: String?): String? {
        val value = raw?.trim()?.takeIf { it.isNotEmpty() && it.length <= 1024 } ?: return null
        val uri = runCatching { java.net.URI(value) }.getOrNull() ?: return null
        val scheme = uri.scheme?.lowercase(java.util.Locale.ROOT)
        val host = uri.host?.lowercase(java.util.Locale.ROOT) ?: return null
        if (scheme !in setOf("http", "https") || uri.userInfo != null || uri.rawQuery != null || uri.rawFragment != null ||
            uri.port !in -1..65535) return null
        val port = uri.port.takeUnless { it == -1 || (it == 443 && scheme == "https") || (it == 80 && scheme == "http") }
        val authority = if (host.contains(':') && !host.startsWith('[')) "[$host]" else host
        return "$scheme://$authority" + (port?.let { ":$it" } ?: "") + uri.rawPath.orEmpty().trimEnd('/')
    }

    fun key(origin: String?): String? = canonical(origin)?.let {
        java.security.MessageDigest.getInstance("SHA-256").digest(it.toByteArray(Charsets.UTF_8))
            .joinToString("") { byte -> "%02x".format(byte) }
    }
}

/** V1 tags are recognizable but do not authorize an action on any gateway. */
data class MessageNotificationIdentity(
    val ownerId: String, val conversationId: String, val messageId: String, val gatewayKey: String? = null,
) {
    val tag: String get() = (if (gatewayKey == null) V1 else V2 + gatewayKey + "/") +
        listOf(ownerId, conversationId, messageId).joinToString("/") {
            java.net.URLEncoder.encode(it, "UTF-8").replace("+", "%20")
        }

    companion object {
        private const val V1 = "pulse-msg-v1/"
        private const val V2 = "pulse-msg-v2/"
        private val validKey = Regex("[a-f0-9]{64}")

        fun parse(tag: String?): MessageNotificationIdentity? {
            if (tag == null || tag.length > 5000) return null
            val parts = when {
                tag.startsWith(V2) -> tag.removePrefix(V2).split('/')
                tag.startsWith(V1) -> tag.removePrefix(V1).split('/')
                else -> return null
            }
            val gateway = if (tag.startsWith(V2)) {
                if (parts.size != 4 || !validKey.matches(parts[0])) return null
                parts[0]
            } else {
                if (parts.size != 3) return null
                null
            }
            val decoded = runCatching {
                parts.takeLast(3).map { java.net.URLDecoder.decode(it, "UTF-8") }
            }.getOrNull() ?: return null
            if (decoded.any { it.isBlank() || it.length > 128 }) return null
            return MessageNotificationIdentity(decoded[0], decoded[1], decoded[2], gateway)
        }
    }
}

/** An exact signed notification proof target; no unread counts or message content. */
data class MessageNotificationTarget(val conversationId: String, val messageId: String)
