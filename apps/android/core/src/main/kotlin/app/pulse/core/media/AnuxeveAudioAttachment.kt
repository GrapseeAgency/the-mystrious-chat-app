package app.pulse.core.media

import android.content.Context
import android.media.MediaMetadataRetriever
import android.net.Uri
import android.util.Base64
import java.io.File
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.withContext

/** Import exact, audio-only bytes through the system Files picker. No microphone involved. */
object AnuxeveAudioAttachment {
    val pickerTypes = arrayOf("audio/mpeg", "audio/mp4", "audio/x-m4a", "audio/wav", "audio/x-wav")
    private const val maxBytes = 3_375_000
    data class Prepared(val dataURL: String, val size: Long, val durationMs: Long)

    suspend fun read(context: Context, uri: Uri): Prepared = withContext(Dispatchers.IO) {
        require(uri.scheme=="content") { "Choose a file using the system picker." }
        val job = currentCoroutineContext()
        val bytes = StreamGuard.read(open = {
            checkNotNull(context.contentResolver.openInputStream(uri)) { "Couldn't open that audio file." }
        }) { input ->
            val output = java.io.ByteArrayOutputStream()
            val buffer = ByteArray(32 * 1024)
            while (true) {
                job.ensureActive()
                val n = input.read(buffer)
                if (n < 0) break
                require(n > 0 && output.size() <= maxBytes - n) { "Audio attachments can be up to 3.3 MB." }
                output.write(buffer, 0, n)
            }
            output.toByteArray()
        }
        val (mime, extension)=format(bytes) ?: error("Choose audio in MP3, M4A or WAV format.")
        // Read container metadata from precisely the bytes that will be sent,
        // not from a second read of an external provider's same URI.
        val cache=File(context.cacheDir,"picked-audio").apply{mkdirs()}
        val cutoff=System.currentTimeMillis()-60*60*1000
        cache.listFiles()?.forEach{if(it.name.startsWith("picked-audio-")&&it.lastModified()<cutoff)it.delete()}
        val scratch=File.createTempFile("picked-audio-",".$extension",cache)
        try {
            scratch.writeBytes(bytes)
            currentCoroutineContext().ensureActive()
            val metadata=MediaMetadataRetriever()
            val duration=try {
                metadata.setDataSource(scratch.absolutePath)
                require(metadata.extractMetadata(MediaMetadataRetriever.METADATA_KEY_HAS_AUDIO) == "yes" &&
                    metadata.extractMetadata(MediaMetadataRetriever.METADATA_KEY_HAS_VIDEO) != "yes") {
                    "Choose an audio-only recording."
                }
                metadata.extractMetadata(MediaMetadataRetriever.METADATA_KEY_DURATION)?.toLongOrNull()
            } finally { runCatching { metadata.release() } }
            require(duration!=null && duration in 1L..600_000L) { "Audio must be no longer than ten minutes." }
            currentCoroutineContext().ensureActive()
            Prepared("data:$mime;base64,"+Base64.encodeToString(bytes,Base64.NO_WRAP),bytes.size.toLong(),duration)
        } finally { scratch.delete() }
    }

    private fun format(data:ByteArray):Pair<String,String>? {
        if (data.size<12) return null
        fun ascii(from:Int,to:Int)=String(data,from,to-from,Charsets.US_ASCII)
        val head=data[1].toInt() and 255
        val mpegFrame=(data[0].toInt() and 255)==255 && (head and 224)==224 &&
            (head and 24)!=8 && (head and 6)!=0 && (data[2].toInt() and 240) !in listOf(0,240)
        return when {
            ascii(0,4)=="RIFF" && ascii(8,12)=="WAVE" -> "audio/wav" to "wav"
            ascii(4,8)=="ftyp" -> "audio/mp4" to "m4a"
            ascii(0,3)=="ID3" || mpegFrame -> "audio/mpeg" to "mp3"
            else -> null
        }
    }
}
