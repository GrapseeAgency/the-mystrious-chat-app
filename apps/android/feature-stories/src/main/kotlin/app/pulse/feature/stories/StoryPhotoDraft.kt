package app.pulse.feature.stories

import android.util.Base64
import java.util.UUID

/** One in-memory photo version. No network activity until Post calls upload. */
class StoryPhotoDraft private constructor(
    val dataUrl: String,
    val preview: ByteArray,
    private var uploadKey: String,
) {
    internal val localId: String = uploadKey
    private var uploadedPath: String? = null

    fun renewExpiredUpload() {
        uploadedPath = null
        uploadKey = UUID.randomUUID().toString()
    }

    suspend fun upload(send: suspend (String, String) -> Result<String>): String {
        uploadedPath?.let { return it }
        val result = send(dataUrl, uploadKey).getOrThrow()
        uploadedPath = result
        return result
    }

    companion object {
        private const val JPEG_PREFIX = "data:image/jpeg;base64,"
        private const val MAX_BYTES = 3_375_000
        private const val MAX_ENCODED = 4_500_000

        fun prepare(dataUrl: String, previous: StoryPhotoDraft? = null): StoryPhotoDraft {
            if(previous!=null&&previous.dataUrl==dataUrl)return previous
            require(dataUrl.startsWith(JPEG_PREFIX) && dataUrl.length <= JPEG_PREFIX.length + MAX_ENCODED) {
                "Choose a smaller photo."
            }
            val bytes=Base64.decode(dataUrl.substring(JPEG_PREFIX.length),Base64.DEFAULT)
            require(bytes.size in 1..MAX_BYTES) { "Choose a smaller photo." }
            return StoryPhotoDraft(dataUrl,bytes,UUID.randomUUID().toString())
        }
    }
}
