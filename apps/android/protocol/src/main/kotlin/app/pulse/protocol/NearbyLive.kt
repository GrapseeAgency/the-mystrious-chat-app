package app.pulse.protocol

import kotlin.math.floor
import kotlinx.serialization.Serializable

private val nearbyLiveId = Regex("[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}")
private val nearbyLiveCell = Regex("r1[.](0|[1-9][0-9]{0,2})[.](0|[1-9][0-9]{0,2})")

/** An explicit coarse grid, not a distance estimate. Coordinates are never part of the wire model. */
fun approximateNearbyCell(latitude: Double, longitude: Double): String? {
    if (!latitude.isFinite() || !longitude.isFinite() || latitude < -72.0 || latitude >= 72.0 ||
        longitude < -180.0 || longitude > 180.0) return null
    val west = if (longitude == 180.0) -180.0 else longitude
    val lat = floor((latitude + 72.0) * 4.0).toInt().coerceIn(0, 575)
    val lon = floor((west + 180.0) * 2.0).toInt().coerceIn(0, 719)
    return "r1.$lat.$lon"
}

fun isApproximateNearbyCell(cell: String): Boolean {
    val match = nearbyLiveCell.matchEntire(cell) ?: return false
    return match.groupValues[1].toInt() in 0..575 && match.groupValues[2].toInt() in 0..719
}

data class NearbyLiveVisit(val revision: Long, val generation: Long, val leaseId: String) {
    fun isValid() = revision >= 0 && generation in 0L..Long.MAX_VALUE - 2L && nearbyLiveId.matches(leaseId)
}

@Serializable
data class NearbyLiveCapability(
    val version: Int, val ownerId: String, val revision: Long, val generation: Long, val leaseSeconds: Int,
) {
    fun confirms(owner: String, requestedRevision: Long) = version == 1 && ownerId == owner &&
        revision == requestedRevision && revision >= 0 && generation in 0L..Long.MAX_VALUE - 2L &&
        leaseSeconds == 90
}

@Serializable
data class NearbyLiveStart(
    val version: Int, val ownerId: String, val revision: Long, val generation: Long, val leaseId: String,
    val validForMs: Long,
) {
    fun confirms(owner: String, visit: NearbyLiveVisit) = visit.isValid() && version == 1 &&
        ownerId == owner && revision == visit.revision && generation == visit.generation + 1L &&
        leaseId == visit.leaseId && validForMs in 1L..90_000L
}

@Serializable
data class NearbyLiveStop(
    val version: Int, val ownerId: String, val revision: Long, val generation: Long, val leaseId: String,
    val stopped: Boolean,
) {
    fun confirms(owner: String, visit: NearbyLiveVisit) = visit.isValid() && version == 1 &&
        ownerId == owner && revision == visit.revision && generation == visit.generation &&
        leaseId == visit.leaseId && stopped
}

@Serializable
data class NearbyLivePeople(
    val version: Int, val ownerId: String, val revision: Long, val generation: Long, val leaseId: String,
    val displayForMs: Long, val people: List<AnuxeveDiscoveryPerson>,
) {
    fun confirms(owner: String, visit: NearbyLiveVisit) = visit.isValid() && version == 1 &&
        ownerId == owner && revision == visit.revision && generation == visit.generation + 1L &&
        leaseId == visit.leaseId && displayForMs in 1L..12_000L && (people.isEmpty() || people.size in 3..12) &&
        people.all { it.id.isNotBlank() && it.id != owner && it.name.isNotBlank() } &&
        people.distinctBy { it.id }.size == people.size
}
