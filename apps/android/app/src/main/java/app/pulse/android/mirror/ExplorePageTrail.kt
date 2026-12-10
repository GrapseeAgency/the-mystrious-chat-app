package app.pulse.android.mirror

/** In-memory navigation only: no rows, profiles, cursor decoding or disk persistence.
 * Five minutes is a client retention ceiling, not a claim that the server still accepts a cursor. */
internal class ExplorePageTrail<K> private constructor(
    private val scope: K, private val here: Mark, private val parents: List<Mark>,
) {
    private data class Mark(val value: String, val forgetAt: Long?) {
        fun live(now: Long) = forgetAt == null || now < forgetAt
    }

    val cursor: String get() = here.value
    val deadlines: List<Long> get() = (parents + here).mapNotNull { it.forgetAt }

    fun pruned(now: Long): ExplorePageTrail<K>? {
        if (!here.live(now)) return null
        val expired = parents.indexOfLast { !it.live(now) }
        return if (expired < 0) this else ExplorePageTrail(scope, here, parents.drop(expired + 1))
    }

    fun previous(key: K, current: String, now: Long): ExplorePageTrail<K>? {
        if (key != scope || current != here.value || !here.live(now)) return null
        val last = parents.lastOrNull()?.takeIf { it.live(now) } ?: return null
        return ExplorePageTrail(key, last, parents.dropLast(1))
    }

    companion object {
        fun <K> advance(prior: ExplorePageTrail<K>?, key: K, current: String, next: String, now: Long): ExplorePageTrail<K> {
            val live = prior?.pruned(now)?.takeIf { it.scope == key && it.here.value == current }
            val parents = when {
                current.isEmpty() -> listOf(Mark("", null))
                live != null -> (live.parents + live.here).takeLast(32)
                else -> emptyList() // Never invent a receipt for an unknown or forgotten page.
            }
            return ExplorePageTrail(key, Mark(next, now + 300_000L), parents)
        }
    }
}
