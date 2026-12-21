package app.pulse.android

import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.withContext

/** The activity's main-thread presentation slot; durable entry decoding runs on IO. */
internal class ShareInPresentation<T : Any>(
    private val idOf: (T) -> String,
    private val readOldest: () -> T?,
    private val diskDispatcher: CoroutineDispatcher = Dispatchers.IO,
) {
    private val visible = MutableStateFlow<T?>(null)
    val current = visible.asStateFlow()
    private var generation = 0L

    suspend fun restore() {
        if (visible.value != null) return
        val request = ++generation
        val entry = withContext(diskDispatcher) { readOldest() }
        // Do not reopen a picker that the user dismissed while disk work finished,
        // even when the current slot has already gone back to null.
        if (request == generation && visible.value == null) visible.value = entry
    }

    fun presentNew(entry: T) {
        if (visible.value != null) return
        generation++
        visible.value = entry
    }

    fun dismiss(id: String) {
        val entry = visible.value ?: return
        if (idOf(entry) != id) return
        generation++
        visible.value = null
    }
}
