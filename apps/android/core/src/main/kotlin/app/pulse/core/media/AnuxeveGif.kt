package app.pulse.core.media

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.net.Uri
import android.util.Base64
import java.io.ByteArrayOutputStream
import java.io.InputStream
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

/** Byte and canvas budgets shared with the Go chat attachment admission. */
object AnuxeveGif {
    const val MIME = "image/gif"
    const val PREFIX = "data:image/gif;base64,"
    const val MAX_BYTES = 8 * 1024 * 1024

    fun remotePath(value: String?): String? {
        if (value == null) return null
        val bare = value.removePrefix("/api/uploads/")
        if (Regex("[0-9a-f]{32}\\.gif").matches(bare)) return "/api/uploads/$bare"
        return value.takeIf { Regex("/api/v2/rooms/[A-Za-z0-9_-]{1,128}/attachments/[a-f0-9]{32}\\?media=gif").matches(it) }
    }

    fun fromStream(input: InputStream): ByteArray {
        val output = ByteArrayOutputStream()
        val chunk = ByteArray(32768)
        while (true) {
            val read = input.read(chunk)
            if (read < 0) break
            check(read > 0 && output.size() <= MAX_BYTES - read) { "Choose a GIF no larger than 8 MiB." }
            output.write(chunk, 0, read)
        }
        return output.toByteArray().also { require(checked(it)) { "Choose a valid GIF within the size and frame limits." } }
    }

    suspend fun readDataUrl(context: Context, uri: Uri): String = withContext(Dispatchers.IO) {
        require(uri.scheme == "content") { "Choose a GIF through the system document picker." }
        val data = checkNotNull(context.contentResolver.openInputStream(uri)) { "Couldn't open the selected GIF." }
            .use(::fromStream)
        require(poster(data) != null) { "The selected GIF couldn't be decoded." }
        PREFIX + Base64.encodeToString(data, Base64.NO_WRAP)
    }

    fun fromDataUrl(value: String): ByteArray {
        require(value.startsWith(PREFIX) && value.length <= PREFIX.length + 4 * ((MAX_BYTES + 2) / 3))
        return Base64.decode(value.substring(PREFIX.length), Base64.NO_WRAP).also { require(checked(it)) }
    }

    fun poster(data: ByteArray): Bitmap? = if (checked(data)) {
        BitmapFactory.decodeByteArray(data, 0, data.size, BitmapFactory.Options().apply { inSampleSize = 2 })
    } else null

    fun checked(data: ByteArray): Boolean {
        if (data.size !in 14..MAX_BYTES) return false
        val signature = String(data, 0, 6, Charsets.US_ASCII)
        if (signature != "GIF87a" && signature != "GIF89a") return false
        fun u(i: Int) = data[i].toInt() and 255
        fun le(i: Int) = u(i) or (u(i + 1) shl 8)
        val width = le(6)
        val height = le(8)
        if (width !in 1..2048 || height !in 1..2048) return false
        var at = 13
        fun palette(flags: Int): Boolean {
            if (flags and 128 != 0) at += 3 * (1 shl (1 + (flags and 7)))
            return at < data.size
        }
        fun blocks(): Boolean {
            while (at < data.size) {
                val n = u(at++)
                if (n == 0) return true
                at += n
            }
            return false
        }
        if (!palette(u(10))) return false
        var frames = 0
        while (at < data.size) {
            when (u(at++)) {
                0x21 -> {
                    if (at >= data.size) return false
                    at++
                    if (!blocks()) return false
                }
                0x2c -> {
                    if (data.size - at < 9) return false
                    val x = le(at); val y = le(at + 2)
                    val w = le(at + 4); val h = le(at + 6)
                    val flags = u(at + 8)
                    at += 9; frames++
                    if (w < 1 || h < 1 || x + w > width || y + h > height || frames > 180 ||
                        width.toLong() * height * frames > 24_000_000L || !palette(flags)) return false
                    at++
                    if (!blocks()) return false
                }
                0x3b -> return frames > 0 && at == data.size
                else -> return false
            }
        }
        return false
    }
}
