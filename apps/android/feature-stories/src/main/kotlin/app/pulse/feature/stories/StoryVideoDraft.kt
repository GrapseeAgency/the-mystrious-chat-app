package app.pulse.feature.stories

import java.util.UUID

/** A validated local MP4. Its stable identity is not a remote asset path. */
class StoryVideoDraft(val bytes:ByteArray) {
    init { require(bytes.size in 1..(10*1024*1024)) { "Choose an MP4 no larger than 10 MiB." } }
    val localId:String=UUID.randomUUID().toString()
    private var uploadedPath:String?=null
    private var uploadKey:String=localId

    fun renewExpiredUpload() {
        uploadedPath = null
        uploadKey = UUID.randomUUID().toString()
    }

    suspend fun upload(send:suspend (ByteArray,String)->Result<String>):String{
        uploadedPath?.let { return it }
        val path=send(bytes,uploadKey).getOrThrow()
        uploadedPath=path
        return path
    }
}
