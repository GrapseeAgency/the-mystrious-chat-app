package app.pulse.data.repository

import android.util.AtomicFile
import app.pulse.protocol.isGlobalSendId
import java.io.File
import java.io.FileNotFoundException
import java.io.IOException

/** Stores one opaque send ID per account and gateway. Never saves message text. */
internal class GlobalSendJournal(private val file: File) {
    private companion object { val lock = Any() }
    private val atomic = AtomicFile(file)

    private fun readLocked(): String? {
        val bytes = ByteArray(37)
        val length = try {
            atomic.openRead().use { stream ->
                var count = 0
                while (count < bytes.size) {
                    val read = stream.read(bytes, count, bytes.size - count)
                    if (read < 0) break
                    if (read == 0) throw IOException("Global Chat recovery record is unreadable")
                    count += read
                }
                count
            }
        } catch (error: FileNotFoundException) {
            if (file.exists() || File(file.path + ".bak").exists()) throw error
            return null
        }
        check(length == 36)
        return bytes.copyOf(length).decodeToString().also { check(isGlobalSendId(it)) }
    }

    fun pending(): String? = synchronized(lock) { readLocked() }

    fun record(clientId: String) {
        synchronized(lock) {
            check(isGlobalSendId(clientId))
            val existing = readLocked()
            if (existing == clientId) return
            check(existing == null) { "Resolve the previous public send first." }
            val output = atomic.startWrite()
            try {
                output.write(clientId.encodeToByteArray())
                output.fd.sync()
                atomic.finishWrite(output)
            } catch (error: Exception) {
                atomic.failWrite(output)
                throw error
            }
            check(readLocked() == clientId)
        }
    }

    fun remove(clientId: String) {
        synchronized(lock) {
            val existing = readLocked() ?: return
            check(existing == clientId)
            atomic.delete()
            check(readLocked() == null)
        }
    }
}
