package app.pulse.ui.media

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Matrix
import android.net.Uri
import android.util.Base64
import androidx.exifinterface.media.ExifInterface
import app.pulse.core.media.PulseMedia
import java.io.ByteArrayOutputStream
import java.io.File
import java.io.IOException
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.withContext
import kotlin.coroutines.coroutineContext

enum class ChatPhotoQuality(val wire:String,val maxEdge:Int,val jpeg:Int){
    SAVER("saver",960,68),BALANCED("balanced",1280,82),DETAIL("detail",1280,91);
    companion object{fun from(value:String)=entries.firstOrNull{it.wire==value}?:BALANCED}
}
val LocalChatPhotoQuality=androidx.compose.runtime.staticCompositionLocalOf{ChatPhotoQuality.BALANCED}

/** Shared gallery/camera/story preparation. Never decode the full source just to shrink it. */
object ImagePreparation {
    const val MAX_SOURCE_BYTES: Long = 64L * 1024 * 1024

    /**
     * R43 - peak-memory bound: ONE image preparation at a time app-wide
     * (chat, camera, stories and the share-in sheet all funnel through
     * [imageToDataUrl]). Old devices must never hold two decoded bitmaps +
     * scaled copies for two simultaneous picks; a Mutex (not a semaphore)
     * keeps the bound without experimental-API opt-ins.
     */
    private val preparationMutex = kotlinx.coroutines.sync.Mutex()

    suspend fun <R> withPreparationPermit(block: suspend () -> R): R {
        preparationMutex.lock()
        try { return block() } finally { preparationMutex.unlock() }
    }

    suspend fun imageToDataUrl(context: Context, uri: Uri, chat:ChatPhotoQuality?=null, profileCover:Boolean=false): Result<String> = withContext(Dispatchers.IO) {
        val maxEdge=chat?.maxEdge ?: PulseMedia.MAX_IMAGE_DIMENSION_PX
        withPreparationPermit {
            val owned = mutableListOf<Bitmap>()
            fun own(bitmap: Bitmap): Bitmap = bitmap.also { owned.add(it) }
            var source: File? = null
            try {
                coroutineContext.ensureActive()
                // Read a provider only once. Bounds, EXIF and pixels must describe the same bytes,
                // even for a cloud/third-party provider whose subsequent streams could differ.
                val file = File.createTempFile("pulse-photo-", ".source", context.cacheDir)
                source = file
                // R43 - StreamGuard owns this stream: cancellation or the 120s
                // deadline closes it, unblocking a provider read blocked BELOW
                // the chunk loop (a hung cloud provider past every ensureActive
                // checkpoint). The guard closes; no use{} here.
                app.pulse.core.media.StreamGuard.read(
                    open = {
                        context.contentResolver.openInputStream(uri)
                            ?: throw IOException("Could not read the selected image")
                    },
                ) { stream ->
                    file.outputStream().use { output ->
                        val buffer = ByteArray(64 * 1024)
                        var total = 0L
                        while (true) {
                            coroutineContext.ensureActive()
                            val count = stream.read(buffer)
                            if (count < 0) break
                            if (count == 0) throw IOException("Photo provider returned no data")
                            total += count
                            require(total <= MAX_SOURCE_BYTES) { "Choose a source photo smaller than 64 MB" }
                            output.write(buffer, 0, count)
                        }
                    }
                }
                val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
                // Bounds-only decoding MUST return null; inspect the populated dimensions instead.
                BitmapFactory.decodeFile(file.absolutePath, bounds)
                require(bounds.outWidth > 0 && bounds.outHeight > 0) { "Not a readable image" }
                var sample = 1
                while (maxOf(bounds.outWidth, bounds.outHeight) / (sample * 2) >= maxEdge) sample *= 2
                coroutineContext.ensureActive()
                var bitmap = own(BitmapFactory.decodeFile(file.absolutePath, BitmapFactory.Options().apply { inSampleSize = sample })
                    ?: throw IOException("Could not decode the selected image"))
                val edge = maxOf(bitmap.width, bitmap.height)
                if (edge > maxEdge) {
                    val scale = maxEdge.toDouble() / edge
                    val scaled = own(Bitmap.createScaledBitmap(bitmap, (bitmap.width * scale).toInt().coerceAtLeast(1),
                        (bitmap.height * scale).toInt().coerceAtLeast(1), true))
                    if (scaled !== bitmap) bitmap.recycle()
                    bitmap = scaled
                }
                val orientation = try {
                    ExifInterface(file).getAttributeInt(ExifInterface.TAG_ORIENTATION, ExifInterface.ORIENTATION_NORMAL)
                } catch (_: IOException) { ExifInterface.ORIENTATION_NORMAL }
                val matrix = Matrix().apply {
                    when (orientation) {
                        ExifInterface.ORIENTATION_FLIP_HORIZONTAL -> setScale(-1f, 1f)
                        ExifInterface.ORIENTATION_ROTATE_180 -> setRotate(180f)
                        ExifInterface.ORIENTATION_FLIP_VERTICAL -> setScale(1f, -1f)
                        ExifInterface.ORIENTATION_TRANSPOSE -> { setRotate(90f); postScale(-1f, 1f) }
                        ExifInterface.ORIENTATION_ROTATE_90 -> setRotate(90f)
                        ExifInterface.ORIENTATION_TRANSVERSE -> { setRotate(270f); postScale(-1f, 1f) }
                        ExifInterface.ORIENTATION_ROTATE_270 -> setRotate(270f)
                    }
                }
                if (!matrix.isIdentity) {
                    val oriented = own(Bitmap.createBitmap(bitmap, 0, 0, bitmap.width, bitmap.height, matrix, true))
                    if (oriented !== bitmap) bitmap.recycle()
                    bitmap = oriented
                }
                if (profileCover) {
                    // The owner profile displays a 2:1 cover. Apply EXIF first
                    // so portrait picks crop the exact centered area rendered.
                    val height=minOf(bitmap.height,bitmap.width/2)
                    require(height>0) { "Choose a wider photo." }
                    val width=height*2
                    if(width!=bitmap.width||height!=bitmap.height){
                        val crop=own(Bitmap.createBitmap(bitmap,(bitmap.width-width)/2,(bitmap.height-height)/2,width,height))
                        if(crop!==bitmap)bitmap.recycle()
                        bitmap=crop
                    }
                }
                // JPEG has no alpha. Flatten explicitly instead of turning transparent pixels black.
                val opaque = own(Bitmap.createBitmap(bitmap.width, bitmap.height, Bitmap.Config.ARGB_8888))
                Canvas(opaque).apply { drawColor(Color.WHITE); drawBitmap(bitmap, 0f, 0f, null) }
                bitmap.recycle()
                coroutineContext.ensureActive()
                fun encode(quality:Int)=ByteArrayOutputStream().use { output ->
                    check(opaque.compress(Bitmap.CompressFormat.JPEG,quality,output)) { "Could not encode the image" }
                    output.toByteArray()
                }
                var quality=chat?.jpeg ?: PulseMedia.IMAGE_JPEG_QUALITY
                var bytes=encode(quality)
                if(chat!=null||profileCover){
                    while(bytes.size>3_375_000&&quality>55){
                        coroutineContext.ensureActive()
                        quality=(quality-12).coerceAtLeast(55)
                        bytes=encode(quality)
                    }
                    require(bytes.size<=3_375_000){"Choose a smaller photo."}
                }
                coroutineContext.ensureActive()
                Result.success("data:image/jpeg;base64," + Base64.encodeToString(bytes, Base64.NO_WRAP))
            } catch (cancelled: CancellationException) {
                throw cancelled
            } catch (error: Exception) {
                Result.failure(error)
            } finally {
                owned.forEach { if (!it.isRecycled) it.recycle() }
                source?.delete()
            }
        }
    }
}
