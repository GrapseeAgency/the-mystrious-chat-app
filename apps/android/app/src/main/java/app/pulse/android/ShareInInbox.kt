package app.pulse.android

import android.content.Context
import org.json.JSONObject
import java.io.File

/**
 * R42 - persistent share-in inbox. An external share is prepared (provider
 * bytes copied app-private, text captured) the moment it arrives - while the
 * URI grant is still fresh - and the entry then lives in filesDir/share-in
 * until it is durably queued into a conversation or explicitly removed.
 * A process death between "shared into Pulse" and "picked a conversation"
 * no longer loses the share; only a durable queue success or the user's
 * explicit Remove consumes an entry.
 */
object ShareInInbox {
    private const val DIR = "share-in"

    data class Entry(
        val id: String,
        val kind: String, // "text" | "image" | "file"
        val text: String? = null,
        val dataUrl: String? = null,
        val fileName: String? = null,
        val fileSize: Long? = null,
        val receivedAt: Long,
    )

    private fun dir(context: Context): File = File(context.filesDir, DIR).apply { mkdirs() }
    private fun file(context: Context, id: String): File {
        require(runCatching { java.util.UUID.fromString(id).toString() == id }.getOrDefault(false)) { "Invalid share reference" }
        return File(dir(context), "$id.json")
    }
    private const val MAX_ENTRY_BYTES = 15L * 1024 * 1024

    fun store(context: Context, kind: String, text: String?, dataUrl: String?, fileName: String?, fileSize: Long?): Entry {
        val entry = Entry(
            id = java.util.UUID.randomUUID().toString(),
            kind = kind, text = text, dataUrl = dataUrl, fileName = fileName, fileSize = fileSize,
            receivedAt = System.currentTimeMillis())
        val json = JSONObject()
            .put("id", entry.id).put("kind", entry.kind)
            .put("text", entry.text ?: JSONObject.NULL)
            .put("dataUrl", entry.dataUrl ?: JSONObject.NULL)
            .put("fileName", entry.fileName ?: JSONObject.NULL)
            .put("fileSize", entry.fileSize ?: JSONObject.NULL)
            .put("receivedAt", entry.receivedAt)
        // A failed atomic publish must not create a partial final file or
        // report success. Flush the prepared entry before publishing it.
        val tmp = File(dir(context), "${entry.id}.json.tmp")
        val bytes = json.toString().toByteArray(Charsets.UTF_8)
        require(bytes.size.toLong() <= MAX_ENTRY_BYTES) { "Shared content is too large" }
        try {
            java.io.FileOutputStream(tmp).use { output ->
                output.write(bytes)
                output.fd.sync()
            }
            check(tmp.renameTo(file(context, entry.id))) { "Could not save shared content" }
        } finally {
            tmp.delete()
        }
        return entry
    }

    // Materialize only the oldest pending entry. Each decoded payload can be large.
    fun oldest(context: Context): Entry? = pending(context).minByOrNull { it.receivedAt }

    fun load(context: Context): List<Entry> = pending(context).sortedBy { it.receivedAt }.toList()

    private fun pending(context: Context): Sequence<Entry> =
        dir(context).listFiles { f -> f.name.endsWith(".json") }.orEmpty().asSequence().mapNotNull { f ->
            try {
                if (!f.isFile || f.length() !in 1L..MAX_ENTRY_BYTES) return@mapNotNull null
                val json = JSONObject(f.readText())
                val id = json.getString("id")
                if (file(context, id).name != f.name) return@mapNotNull null
                val kind = json.getString("kind")
                if (kind !in setOf("text", "image", "file")) return@mapNotNull null
                if (kind == "text" && json.optString("text").isBlank()) return@mapNotNull null
                if (kind != "text" && (json.isNull("dataUrl") || json.optString("dataUrl").isBlank())) return@mapNotNull null
                Entry(
                    id = id,
                    kind = kind,
                    text = if (json.isNull("text")) null else json.getString("text"),
                    dataUrl = if (json.isNull("dataUrl")) null else json.getString("dataUrl"),
                    fileName = if (json.isNull("fileName")) null else json.getString("fileName"),
                    fileSize = if (json.isNull("fileSize")) null else json.getLong("fileSize"),
                    receivedAt = json.getLong("receivedAt"))
            } catch (_: Exception) { null }
        }

    /** Consumption: only a durable queue success or an explicit remove consumes an entry. */
    fun remove(context: Context, id: String) {
        file(context, id).delete()
    }
}
