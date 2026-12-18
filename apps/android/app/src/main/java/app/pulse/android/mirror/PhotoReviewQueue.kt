package app.pulse.android.mirror

/** Bounded picker grants, not a second outbox. A confirmed send advances exactly once;
 * only the currently reviewed image is handed to the durable native attachment journal. */
internal class PhotoReviewQueue<T> private constructor(
    val selectionId: String, private val items: List<T>, private val index: Int,
) {
    val current: T get() = items[index]
    val position: Int get() = index + 1
    val size: Int get() = items.size

    fun afterConfirmed(confirmed: String, nextId: String): PhotoReviewQueue<T>? =
        if (confirmed != selectionId || nextId == selectionId || index + 1 >= size) null
        else PhotoReviewQueue(nextId, items, index + 1)

    companion object {
        const val LIMIT = 6
        fun <T> start(id: String, selected: List<T>): PhotoReviewQueue<T> {
            require(selected.isNotEmpty())
            return PhotoReviewQueue(id, selected.asSequence().distinct().take(LIMIT).toList(), 0)
        }
    }
}

/** Input is restricted to neighboring photo rows already cleared by the room's visibility rules.
 * A null is a hard boundary (including unread dividers and unshareable media). */
internal data class AlbumPhoto<T>(val id: String, val sender: String, val topic: String?, val timeMs: Long, val value: T)

internal fun <T> nativePhotoStacks(items: List<AlbumPhoto<T>?>): Map<String, List<T>> {
    val result = mutableMapOf<String, List<T>>()
    val run = mutableListOf<AlbumPhoto<T>>()
    fun flush() {
        if (run.size > 1) {
            val album = run.map { it.value }
            run.forEach { result[it.id] = album }
        }
        run.clear()
    }
    for (item in items) {
        if (item == null) { flush(); continue }
        val prev = run.lastOrNull()
        if (prev != null && (item.sender != prev.sender || item.topic != prev.topic ||
                    item.timeMs < prev.timeMs || item.timeMs - prev.timeMs > 90_000L)) flush()
        run.add(item)
    }
    flush()
    return result
}
