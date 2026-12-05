package app.pulse.domain.push

data class PushRegistrationScope(val owner: String, val epoch: String, val gateway: String)
data class PushQuietHours(val startMinute: Int, val endMinute: Int, val timeZone: String)
