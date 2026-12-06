package app.pulse.android.mirror

import android.app.Service
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.ServiceConnection
import android.graphics.Bitmap
import android.graphics.Color
import android.graphics.pdf.PdfRenderer
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.HandlerThread
import android.os.IBinder
import android.os.Looper
import android.os.Message
import android.os.Messenger
import android.os.ParcelFileDescriptor
import android.os.Process
import android.os.SharedMemory
import android.system.OsConstants
import androidx.annotation.RequiresApi
import java.io.File
import java.io.FileOutputStream
import java.nio.ByteBuffer
import kotlin.coroutines.resume
import kotlin.coroutines.resumeWithException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.suspendCancellableCoroutine
import kotlinx.coroutines.withContext

private const val RenderPage = 1
private const val PageResult = 2
private const val MaxDocument = 4 * 1024 * 1024
private const val MaxPage = 1440
private const val MaxPages = 100

/** Non-exported isolated service. Receives only a read-only descriptor and
 * page index, never application storage, network state, or a signed session. */
@RequiresApi(Build.VERSION_CODES.P)
class RetainedPdfProcess : Service() {
    private var thread: HandlerThread? = null
    private var endpoint: Messenger? = null

    override fun onBind(intent: Intent): IBinder? {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.P || !Process.isIsolated()) return null
        if (endpoint == null) {
            val worker = HandlerThread("retained-pdf-render").apply { start() }
            thread = worker
            endpoint = Messenger(Handler(worker.looper) { request ->
                if (request.what == RenderPage) render(request)
                true
            })
        }
        return endpoint?.binder
    }

    override fun onDestroy() {
        thread?.quitSafely()
        thread = null
        endpoint = null
        super.onDestroy()
    }

    @RequiresApi(Build.VERSION_CODES.P)
    @Suppress("DEPRECATION")
    private fun render(request: Message) {
        val data = request.data
        val fd = data.getParcelable<ParcelFileDescriptor>("document") ?: return
        val page = data.getInt("page", -1)
        val response = Bundle().apply { putInt("page", page) }
        var transferred = false
        var pixels: SharedMemory? = null
        try {
            require(fd.statSize in 5L..MaxDocument.toLong() && page in 0 until MaxPages)
            val renderer = PdfRenderer(fd)
            transferred = true
            renderer.use {
                val pages = it.pageCount
                require(pages in 1..MaxPages && page < pages)
                it.openPage(page).use { pdf ->
                    require(pdf.width in 1..20_000 && pdf.height in 1..20_000)
                    val scale = minOf(2.0, MaxPage.toDouble() / maxOf(pdf.width, pdf.height))
                    val width = (pdf.width * scale).toInt().coerceIn(1, MaxPage)
                    val height = (pdf.height * scale).toInt().coerceIn(1, MaxPage)
                    val bitmap = Bitmap.createBitmap(width, height, Bitmap.Config.ARGB_8888)
                    try {
                        bitmap.eraseColor(Color.WHITE)
                        pdf.render(bitmap, null, null, PdfRenderer.Page.RENDER_MODE_FOR_DISPLAY)
                        require(bitmap.rowBytes == width * 4)
                        val region = SharedMemory.create("retained-page", width * height * 4)
                        pixels = region
                        val memory = region.mapReadWrite()
                        try { bitmap.copyPixelsToBuffer(memory) } finally { SharedMemory.unmap(memory) }
                        check(region.setProtect(OsConstants.PROT_READ))
                        response.putInt("pages", pages)
                        response.putInt("width", width)
                        response.putInt("height", height)
                        response.putParcelable("pixels", region)
                    } finally {
                        bitmap.recycle()
                    }
                }
            }
        } catch (_: Exception) {
            response.remove("pixels")
        } finally {
            if (!transferred) runCatching { fd.close() }
        }
        val result = Message.obtain(null, PageResult).apply { this.data = response }
        try { runCatching { request.replyTo?.send(result) } } finally { pixels?.close() }
    }
}

internal data class RetainedPdfRaster(val pages: Int, val image: Bitmap)

private fun anonymousPdf(context: Context, document: ByteArray): ParcelFileDescriptor {
    require(document.size in 5..MaxDocument && document.take(5).toByteArray().contentEquals("%PDF-".toByteArray()))
    val scratch = File.createTempFile("retained-page-", ".tmp", context.cacheDir)
    var owned: ParcelFileDescriptor? = null
    try {
        FileOutputStream(scratch).use { output ->
            val fd = ParcelFileDescriptor.open(scratch, ParcelFileDescriptor.MODE_READ_ONLY)
            owned = fd
            // Never write bytes until the on-disk name has been removed.
            check(scratch.delete())
            output.write(document)
        }
        return checkNotNull(owned).also { owned = null }
    } finally {
        runCatching { owned?.close() }
        if (scratch.exists()) scratch.delete()
    }
}

@RequiresApi(Build.VERSION_CODES.P)
internal suspend fun renderRetainedPdf(context: Context, bytes: ByteArray, page: Int): RetainedPdfRaster =
    withContext(Dispatchers.IO) {
        anonymousPdf(context, bytes).use { fd ->
            val pageData = withContext(Dispatchers.Main.immediate) {
                bindRetainedPdf(context.applicationContext, fd, page)
            }
            val image = Bitmap.createBitmap(pageData.width, pageData.height, Bitmap.Config.ARGB_8888)
            try {
                check(image.rowBytes == pageData.width * 4 && image.byteCount == pageData.data.size)
                image.copyPixelsFromBuffer(ByteBuffer.wrap(pageData.data))
                RetainedPdfRaster(pageData.pages, image)
            } catch (failure: Exception) {
                image.recycle()
                throw failure
            }
        }
    }

private data class RetainedPdfPageData(val pages: Int, val width: Int, val height: Int, val data: ByteArray)

@RequiresApi(Build.VERSION_CODES.P)
@Suppress("DEPRECATION")
private suspend fun bindRetainedPdf(context: Context, fd: ParcelFileDescriptor, page: Int): RetainedPdfPageData {
    var binding: ServiceConnection? = null
    var bound = false
    try {
        return suspendCancellableCoroutine { waiter ->
            fun fail() {
                if (waiter.isActive) waiter.resumeWithException(IllegalStateException("PDF page unavailable."))
            }
            val reply = Messenger(Handler(Looper.getMainLooper()) { message ->
                try {
                    val data = message.data
                    data.classLoader = SharedMemory::class.java.classLoader
                    data.getParcelable<SharedMemory>("pixels")?.use { pixels ->
                        if (!waiter.isActive) return@Handler true
                        val total = data.getInt("pages")
                        val width = data.getInt("width")
                        val height = data.getInt("height")
                        require(message.what == PageResult && data.getInt("page", -1) == page &&
                            total in 1..MaxPages && page in 0 until total && width in 1..MaxPage && height in 1..MaxPage)
                        val length = width * height * 4
                        require(pixels.size == length)
                        val buffer = pixels.mapReadOnly()
                        val bytes = try { ByteArray(length).also { buffer.get(it) } } finally { SharedMemory.unmap(buffer) }
                        if (waiter.isActive) waiter.resume(RetainedPdfPageData(total, width, height, bytes))
                    } ?: fail()
                } catch (_: Exception) { fail() }
                true
            })
            val connection = object : ServiceConnection {
                override fun onServiceConnected(name: ComponentName, service: IBinder) {
                    if (!waiter.isActive) return
                    try {
                        Messenger(service).send(Message.obtain(null, RenderPage).apply {
                            replyTo = reply
                            data = Bundle().apply {
                                putParcelable("document", fd)
                                putInt("page", page)
                            }
                        })
                    } catch (_: Exception) { fail() }
                }
                override fun onServiceDisconnected(name: ComponentName) = fail()
                override fun onBindingDied(name: ComponentName) = fail()
                override fun onNullBinding(name: ComponentName) = fail()
            }
            binding = connection
            bound = context.bindService(Intent(context, RetainedPdfProcess::class.java), connection, Context.BIND_AUTO_CREATE)
            if (!bound) fail()
        }
    } finally {
        binding?.takeIf { bound }?.let { runCatching { context.unbindService(it) } }
    }
}
