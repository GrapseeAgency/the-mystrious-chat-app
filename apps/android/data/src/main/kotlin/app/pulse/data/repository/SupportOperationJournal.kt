package app.pulse.data.repository

import android.util.AtomicFile
import app.pulse.protocol.AnuxeveSupportOperation
import app.pulse.protocol.PulseJson
import java.io.File
import java.io.FileNotFoundException
import java.io.IOException

/** One unresolved intent per account database. Never stores support content. */
internal class SupportOperationJournal(private val file: File) {
    // A replacement repository in the same process must still serialize with
    // its predecessor until old in-flight tasks have finished unwinding.
    private companion object { val lock = Any() }
    private val atomic = AtomicFile(file)

    private fun readLocked(): AnuxeveSupportOperation? {
        val bytes = try {
            atomic.openRead().use { stream -> stream.readBytesBounded() }
        } catch (e: FileNotFoundException) {
            if (file.exists() || File(file.path + ".bak").exists()) throw e
            return null
        }
        return PulseJson.decodeFromString(AnuxeveSupportOperation.serializer(), bytes.decodeToString()).validated()
    }

    private fun java.io.InputStream.readBytesBounded(): ByteArray {
        val bytes = ByteArray(512)
        var size = 0
        while (size < bytes.size) {
            val count = read(bytes, size, bytes.size - size)
            if (count < 0) return bytes.copyOf(size)
            if (count == 0) throw IOException("Support recovery record unreadable")
            size += count
        }
        throw IOException("Support recovery record too large")
    }

    fun read(): AnuxeveSupportOperation? = synchronized(lock) { readLocked() }

    fun record(value: AnuxeveSupportOperation) = synchronized(lock) {
        check(readLocked() == null)
        val bytes = PulseJson.encodeToString(AnuxeveSupportOperation.serializer(), value.validated()).encodeToByteArray()
        val output = atomic.startWrite()
        try {
            output.write(bytes)
            output.fd.sync()
            atomic.finishWrite(output)
        } catch (error: Exception) {
            atomic.failWrite(output)
            throw error
        }
        check(readLocked() == value) { "Support recovery record not saved" }
    }

    fun remove(value: AnuxeveSupportOperation) = synchronized(lock) {
        val current = readLocked() ?: return@synchronized
        check(current == value)
        atomic.delete()
        check(readLocked() == null) { "Support recovery record not removed" }
    }
}
