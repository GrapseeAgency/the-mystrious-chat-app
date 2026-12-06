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

/** Separate from the message journal: only a reviewed participation choice. */
internal class GlobalMembershipJournal(private val file: File) {
    private companion object {
        val lock = Any()
        val codec = kotlinx.serialization.json.Json
        val serializer = app.pulse.protocol.GlobalMembershipIntent.serializer()
    }
    private val atomic = AtomicFile(file)

    private fun readLocked(): app.pulse.protocol.GlobalMembershipIntent? {
        val buffer = ByteArray(1025)
        val length = try {
            atomic.openRead().use { stream ->
                var count = 0
                while (count < buffer.size) {
                    val read = stream.read(buffer, count, buffer.size - count)
                    if (read < 0) break
                    if (read == 0) throw IOException("Global membership recovery record is unreadable")
                    count += read
                }
                count
            }
        } catch (error: FileNotFoundException) {
            if (file.exists() || File(file.path + ".bak").exists()) throw error
            return null
        }
        check(length in 1..1024)
        return codec.decodeFromString(serializer, buffer.decodeToString(endIndex = length))
            .also { check(it.valid()) }
    }

    fun pending() = synchronized(lock) { readLocked() }

    fun record(intent: app.pulse.protocol.GlobalMembershipIntent) {
        synchronized(lock) {
            check(intent.valid())
            val existing = readLocked()
            if (existing == intent) return
            // A local decision to cancel is one-way until the server resolves it.
            check(existing == null || (!existing.cancelRequested && intent.cancelRequested &&
                existing.copy(cancelRequested = true) == intent))
            val output = atomic.startWrite()
            try {
                output.write(codec.encodeToString(serializer, intent).encodeToByteArray())
                output.fd.sync()
                atomic.finishWrite(output)
            } catch (error: Exception) {
                atomic.failWrite(output)
                throw error
            }
            check(readLocked() == intent)
        }
    }

    fun remove(intent: app.pulse.protocol.GlobalMembershipIntent) {
        synchronized(lock) {
            val existing = readLocked() ?: return
            check(existing == intent)
            atomic.delete()
            check(readLocked() == null)
        }
    }
}

internal class PriorityRecoveryJournal(private val file: File) {
    private companion object {
        val lock = Any()
        val codec = kotlinx.serialization.json.Json
        val serializer = app.pulse.protocol.PriorityRecoveryIntent.serializer()
    }
    private val atomic = AtomicFile(file)

    private fun readLocked(): app.pulse.protocol.PriorityRecoveryIntent? {
        val buffer = ByteArray(1025)
        val length = try {
            atomic.openRead().use { stream ->
                var count = 0
                while (count < buffer.size) {
                    val read = stream.read(buffer, count, buffer.size - count)
                    if (read < 0) break
                    if (read == 0) throw IOException("Priority contact recovery record is unreadable")
                    count += read
                }
                count
            }
        } catch (error: FileNotFoundException) {
            if (file.exists() || File(file.path + ".bak").exists()) throw error
            return null
        }
        check(length in 1..1024)
        return codec.decodeFromString(serializer, buffer.decodeToString(endIndex = length))
            .also { check(it.valid()) }
    }

    fun pending() = synchronized(lock) { readLocked() }

    fun record(intent: app.pulse.protocol.PriorityRecoveryIntent) {
        synchronized(lock) {
            check(intent.valid())
            val existing = readLocked()
            if (existing == intent) return
            // A local decision to cancel is one-way until the server resolves it.
            check(existing == null || (!existing.cancelRequested && intent.cancelRequested &&
                existing.copy(cancelRequested = true) == intent))
            val output = atomic.startWrite()
            try {
                output.write(codec.encodeToString(serializer, intent).encodeToByteArray())
                output.fd.sync()
                atomic.finishWrite(output)
            } catch (error: Exception) {
                atomic.failWrite(output)
                throw error
            }
            check(readLocked() == intent)
        }
    }

    fun remove(intent: app.pulse.protocol.PriorityRecoveryIntent) {
        synchronized(lock) {
            val existing = readLocked() ?: return
            if(existing!=intent)return
            atomic.delete()
            check(readLocked() == null)
        }
    }
}

internal class ConnectionRecoveryJournal(private val file: File) {
    private companion object {
        val lock = Any()
        val codec = kotlinx.serialization.json.Json
        val serializer = app.pulse.protocol.ConnectionRecoveryIntent.serializer()
    }
    private val atomic = AtomicFile(file)

    private fun readLocked(): app.pulse.protocol.ConnectionRecoveryIntent? {
        val buffer = ByteArray(1025)
        val length = try {
            atomic.openRead().use { stream ->
                var count = 0
                while (count < buffer.size) {
                    val read = stream.read(buffer, count, buffer.size - count)
                    if (read < 0) break
                    if (read == 0) throw IOException("Connection request recovery record is unreadable")
                    count += read
                }
                count
            }
        } catch (error: FileNotFoundException) {
            if (file.exists() || File(file.path + ".bak").exists()) throw error
            return null
        }
        check(length in 1..1024)
        return codec.decodeFromString(serializer, buffer.decodeToString(endIndex = length))
            .also { check(it.valid()) }
    }

    fun pending() = synchronized(lock) { readLocked() }

    fun record(intent: app.pulse.protocol.ConnectionRecoveryIntent) {
        synchronized(lock) {
            check(intent.valid())
            val existing = readLocked()
            if (existing == intent) return
            // A local decision to cancel is one-way until the server resolves it.
            check(existing == null || (!existing.cancelRequested && intent.cancelRequested &&
                existing.copy(cancelRequested = true) == intent))
            val output = atomic.startWrite()
            try {
                output.write(codec.encodeToString(serializer, intent).encodeToByteArray())
                output.fd.sync()
                atomic.finishWrite(output)
            } catch (error: Exception) {
                atomic.failWrite(output)
                throw error
            }
            check(readLocked() == intent)
        }
    }

    fun remove(intent: app.pulse.protocol.ConnectionRecoveryIntent) {
        synchronized(lock) {
            val existing = readLocked() ?: return
            if(existing!=intent)return
            atomic.delete()
            check(readLocked() == null)
        }
    }
}

internal class ProfileAudioPublicationJournal(private val file: File) {
    private companion object {
        val lock = Any()
        val codec = kotlinx.serialization.json.Json
        val serializer = app.pulse.protocol.ProfileAudioPublication.serializer()
    }
    private val atomic = AtomicFile(file)

    private fun readLocked(): app.pulse.protocol.ProfileAudioPublication? {
        val buffer = ByteArray(1025)
        val length = try {
            atomic.openRead().use { stream ->
                var count = 0
                while (count < buffer.size) {
                    val read = stream.read(buffer, count, buffer.size - count)
                    if (read < 0) break
                    if (read == 0) throw IOException("Profile audio publication record is unreadable")
                    count += read
                }
                count
            }
        } catch (error: FileNotFoundException) {
            if (file.exists() || File(file.path + ".bak").exists()) throw error
            return null
        }
        check(length in 1..1024)
        return codec.decodeFromString(serializer, buffer.decodeToString(endIndex = length))
            .also { check(it.valid()) }
    }

    fun pending() = synchronized(lock) { readLocked() }

    fun record(intent: app.pulse.protocol.ProfileAudioPublication) {
        synchronized(lock) {
            check(intent.valid())
            val existing = readLocked()
            if (existing == intent) return
            check(existing==null){"Check the earlier audio save before publishing a replacement."}
            val output = atomic.startWrite()
            try {
                output.write(codec.encodeToString(serializer, intent).encodeToByteArray())
                output.fd.sync()
                atomic.finishWrite(output)
            } catch (error: Exception) {
                atomic.failWrite(output)
                throw error
            }
            check(readLocked() == intent)
        }
    }

    fun remove(intent: app.pulse.protocol.ProfileAudioPublication) {
        synchronized(lock) {
            val existing = readLocked() ?: return
            if(existing!=intent)return
            atomic.delete()
            check(readLocked() == null)
        }
    }
}
