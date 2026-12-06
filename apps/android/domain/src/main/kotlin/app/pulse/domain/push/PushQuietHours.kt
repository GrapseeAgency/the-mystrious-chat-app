package app.pulse.domain.push

data class PushRegistrationScope(val owner: String, val epoch: String, val gateway: String)
data class PushQuietHours(val startMinute: Int, val endMinute: Int, val timeZone: String)

sealed interface PushQuietPolicyReceipt {
    /** The gateway accepted the token but did not establish the requested policy. */
    data object Unconfirmed : PushQuietPolicyReceipt
    /** A null window is a confirmed removal, not an absent receipt. */
    data class Confirmed(val window: PushQuietHours?) : PushQuietPolicyReceipt
}
