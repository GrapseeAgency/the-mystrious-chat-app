package app.pulse.data.repository

import android.content.Context
import app.pulse.data.local.AccountStorageKey
import java.io.File
import java.security.MessageDigest
import java.util.UUID

/** Only generated document/voice scratch copies live under these roots.
 * Drafts, recordings, exported files and legacy unscoped caches never do. */
internal object PrivateRoomCopies {
    private val lock = Any()
    private val retired = mutableSetOf<String>()

    fun scope(origin: String, owner: String, token: String): String =
        MessageDigest.getInstance("SHA-256")
            .digest(("room-copy:v1:" + AccountStorageKey.namespace(origin, owner) + ":" + token).toByteArray(Charsets.UTF_8))
            .joinToString("") { "%02x".format(it) }

    fun available(key: String): Boolean = synchronized(lock) { key !in retired }

    fun newDirectory(context: Context, key: String, audio: Boolean, current: () -> Boolean): File? =
        synchronized(lock) {
            if (key in retired || !current()) return@synchronized null
            val parent = root(context, audio)
            val account = File(parent, key)
            if (parent.canonicalFile != parent || account.canonicalFile != account) return@synchronized null
            if (!account.isDirectory && !account.mkdirs() && !account.isDirectory) return@synchronized null
            val prefix = if (audio) "chataudio-" else "chatdoc-"
            val before = System.currentTimeMillis() - 30 * 60_000L
            account.listFiles()?.asSequence()?.filter { it.name.startsWith(prefix) && it.lastModified() in 1L until before }
                ?.take(16)?.forEach(::discard)
            File(account, prefix + UUID.randomUUID()).takeIf { it.mkdir() }
        }

    /** Move old data out of the live namespace before asynchronous removal.
     * A new binding can never be swept by a previous asynchronous delete. */
    fun detach(context: Context, key: String, revoked: Boolean): List<File> =
        synchronized(lock) {
            if (revoked) retired += key
            listOfNotNull(detachRoot(context, key, false), detachRoot(context, key, true))
        }

    private fun root(context: Context, audio: Boolean) =
        File(context.cacheDir.canonicalFile, if (audio) "chat-audio/private-room-v1" else "downloads/private-room-v1")

    private fun detachRoot(context: Context, key: String, audio: Boolean): File? {
        return runCatching {
            val parent = root(context, audio)
            val source = File(parent, key)
            if (!source.isDirectory || parent.canonicalFile != parent || source.canonicalFile != source) return@runCatching null
            val detached = File(parent, "retired-" + UUID.randomUUID())
            if (source.renameTo(detached)) detached else null
        }.getOrNull()
    }

    /** Do not follow a link out of the app-owned copy tree. */
    fun discard(directory: File) {
        runCatching {
            if (directory.canonicalFile == directory.absoluteFile && directory.isDirectory) {
                directory.listFiles()?.forEach(::discard)
            }
            directory.delete()
        }
    }
}
