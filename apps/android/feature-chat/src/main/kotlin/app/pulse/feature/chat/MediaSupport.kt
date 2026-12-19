package app.pulse.feature.chat

import kotlinx.coroutines.isActive
import app.pulse.ui.PulseIcons
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.provider.OpenableColumns
import android.util.Base64
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.gestures.detectTransformGestures
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.IntSize
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import app.pulse.core.PulseEndpoints
import app.pulse.core.media.PulseMedia
import app.pulse.domain.model.Message
import app.pulse.ui.PulsePalette
import java.io.ByteArrayOutputStream
import java.io.File
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.withContext

/**
 * Wave 1 media pipeline - the Android half of [PulseMedia]: bitmap downscale
 * to the wire's ≤1280px JPEG q0.82 policy, data-URL encoding, document reads
 * with the ≤10MB client gate, FileProvider open/share plumbing and the media
 * BUBBLE renderers (Coil image + document card + fullscreen lightbox).
 */
object MediaSupport {

    /**
     * Image → downscaled JPEG data-URL. Two-pass BitmapFactory decode with
     * inSampleSize (memory-safe), then a bounds-level ≤1280px scale, then
     * JPEG q0.82 - exactly the spec §1.1 upload policy.
     */
    suspend fun imageToDataUrl(context: Context, uri: Uri): Result<String> =
        app.pulse.ui.media.ImagePreparation.imageToDataUrl(context, uri)

    /**
     * D30 camera capture - a fresh JPEG file under cacheDir/camera plus its
     * FileProvider content URI (authority "${applicationId}.files", path
     * pattern "camera/" in res/xml/pulse_file_paths.xml). The system camera
     * app writes the full-resolution shot to THIS uri via
     * ActivityResultContracts.TakePicture; the file then flows through
     * [imageToDataUrl] - the SAME ≤1280px JPEG q0.82 pipeline the gallery
     * picker uses - so camera and gallery uploads are wire-identical.
     */
    fun newCameraCaptureUri(context: Context): Uri {
        val dir = File(context.cacheDir, "camera").apply { mkdirs() }
        val file = File(dir, "capture-${System.currentTimeMillis()}-${java.util.UUID.randomUUID()}.jpg")
        return androidx.core.content.FileProvider.getUriForFile(context, context.packageName + ".files", file)
    }

    /**
     * Recorded voice note → data-URL. Voice is already an encoded AAC/MPEG_4
     * stream (MediaRecorder output) - no bitmap pass, just the same base64
     * chunking shape as [imageToDataUrl] so the wire regex
     * `audio/(webm|mpeg|ogg|wav|mp4|aac)` accepts it.
     */
    suspend fun audioToDataUrl(context: Context, file: File, mime: String = "audio/mp4"): Result<String> =
        withContext(Dispatchers.IO) {
            try {
                val job = currentCoroutineContext()
                // R43 - StreamGuard owns the stream: cancellation or the
                // deadline closes it, unblocking a disk read wedged below the
                // bounded reader (the same close-on-cancel contract as the
                // provider paths).
                val bytes = app.pulse.core.media.StreamGuard.read(
                    open = {
                        file.takeIf { it.exists() && it.length() > 0 }?.inputStream()
                            ?: throw IllegalStateException("Recording file is gone")
                    },
                ) { input -> readBounded(input, 3_374_900) { job.ensureActive() } }
                job.ensureActive()
                require(bytes.isNotEmpty()) { "The recording file is empty" }
                Result.success("data:$mime;base64," + Base64.encodeToString(bytes, Base64.NO_WRAP))
            } catch (cancelled: CancellationException) { throw cancelled
            } catch (failure: Exception) { Result.failure(failure) }
        }

    data class Document(
        val dataUrl: String,
        val fileName: String,
        val mime: String,
        val sizeBytes: Long,
    )

    internal fun readBounded(input: java.io.InputStream, maximum: Int, checkpoint: () -> Unit = {}): ByteArray {
        val output = ByteArrayOutputStream()
        val buffer = ByteArray(64 * 1024)
        while (true) {
            checkpoint()
            val count = input.read(buffer)
            if (count < 0) break
            check(count > 0) { "Attachment provider returned no data" }
            require(output.size() + count <= maximum) { "Attachment exceeds the supported size limit" }
            output.write(buffer, 0, count)
        }
        return output.toByteArray()
    }

    /** Document → data-URL with the ≤10MB client gate (spec §1.1). */
    suspend fun documentToDataUrl(context: Context, uri: Uri): Result<Document> = withContext(Dispatchers.IO) {
        try {
            val job = currentCoroutineContext()
            job.ensureActive()
            val resolver = context.contentResolver
            val name = queryDisplayName(context, uri).trim()
            require(name.isNotEmpty() && name.length <= 120) { "Rename the document to 1–120 characters, then choose it again" }
            val mime = documentMime(resolver.getType(uri), name)
            // R43 - StreamGuard owns the stream: cancellation or the 120s
            // deadline closes it, unblocking a cloud/hung provider read
            // wedged below the bounded reader - the exact "Blocked OS reads"
            // checklist gap.
            val bytes = app.pulse.core.media.StreamGuard.read(
                open = {
                    resolver.openInputStream(uri)
                        ?: throw IllegalStateException("Could not read the selected document")
                },
            ) { input -> readBounded(input, 10 * 1024 * 1024) { job.ensureActive() } }
            require(bytes.isNotEmpty()) { "The selected document is empty" }
            if (!PulseMedia.documentFits(bytes.size.toLong())) {
                throw IllegalStateException("Documents are limited to 10 MB")
            }
            job.ensureActive()
            val size = bytes.size.toLong()
            Result.success(Document(
                dataUrl = "data:$mime;base64," + Base64.encodeToString(bytes, Base64.NO_WRAP),
                fileName = name,
                mime = mime,
                sizeBytes = size,
            ))
        } catch (cancelled: CancellationException) { throw cancelled
        } catch (failure: Exception) { Result.failure(failure) }
    }

    internal fun documentMime(reported: String?, name: String): String {
        val supported = setOf("application/pdf", "application/zip", "text/plain", "text/csv")
        val normalized = reported?.substringBefore(';')?.trim()?.lowercase(java.util.Locale.ROOT)
        if (normalized in supported) return checkNotNull(normalized)
        val fallback = PulseMedia.mimeForFileName(name)
        require(fallback in supported) { "Choose a PDF, ZIP, TXT or CSV document" }
        return fallback // Many document providers report only application/octet-stream.
    }

    private fun queryDisplayName(context: Context, uri: Uri): String {
        val cursor = runCatching {
            context.contentResolver.query(uri, arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null)
        }.getOrNull()
        if (cursor != null) {
            cursor.use { c ->
                if (c.moveToFirst()) {
                    val idx = c.getColumnIndex(OpenableColumns.DISPLAY_NAME)
                    if (idx >= 0) {
                        c.getString(idx)?.takeIf { it.isNotBlank() }?.let { return it }
                    }
                }
            }
        }
        return uri.lastPathSegment ?: "document"
    }

    /** Media URL for message paths - {gateway}/api/uploads/{path} (spec §1.1). */
    fun mediaUrl(path: String?): String? =
        path?.takeIf { it.isNotBlank() }?.let { PulseEndpoints.http("/api/uploads/" + it.removePrefix("/")) }

    /**
     * Absolute-or-relative URL resolver for link-preview thumbnails - the
     * unfurler stores whatever the OG tags carried (relative paths resolve
     * against the gateway origin, absolute URLs pass through untouched).
     */
    fun anyMediaUrl(url: String?): String? =
        url?.takeIf { it.isNotBlank() }?.let {
            if (it.startsWith("http://") || it.startsWith("https://")) it else PulseEndpoints.http(it)
        }

    /** Mime for a downloaded file - extension map with the stored name. */
    fun mimeForFile(fileName: String?): String = PulseMedia.mimeForFileName(fileName)

    /** A verified copy leaves the chat only through the user's OS app choice. */
    fun buildOpenIntent(context: Context, absolutePath: String, mime: String): Intent {
        val uri = fileUri(context, absolutePath)
        val intent = Intent(Intent.ACTION_VIEW).apply { setDataAndType(uri, mime) }
        return singleAttachmentChooser(context, intent, uri, "Open in another app")
    }

    fun buildShareIntent(context: Context, absolutePath: String, mime: String, text: String?): Intent {
        val uri = fileUri(context, absolutePath)
        val intent = Intent(Intent.ACTION_SEND).apply {
            type = mime
            putExtra(Intent.EXTRA_STREAM, uri)
            if (!text.isNullOrBlank()) putExtra(Intent.EXTRA_TEXT, text)
        }
        return singleAttachmentChooser(context, intent, uri, "Share a copy")
    }

    /** Both chooser layers carry the same single, read-only grant. */
    private fun singleAttachmentChooser(context: Context, intent: Intent, uri: Uri, title: String): Intent {
        val clip = android.content.ClipData.newRawUri("pulse-attachment", uri)
        intent.clipData = clip
        intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        var owner = context
        while (owner !is android.app.Activity && owner is android.content.ContextWrapper) {
            val base = owner.baseContext
            if (base === owner) break
            owner = base
        }
        return Intent.createChooser(intent, title).apply {
            clipData = clip
            addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
            if (owner !is android.app.Activity) addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        }
    }

    private fun fileUri(context: Context, absolutePath: String): Uri {
        val file = java.io.File(absolutePath)
        val authority = context.packageName + ".files"
        return androidx.core.content.FileProvider.getUriForFile(context, authority, file)
    }
}

/**
 * Message photos must reach the attachment gate on a new load. A previously
 * authorized decoded bitmap must not stand in for current room access.
 */
fun chatPhotoRequest(context: Context, url: String?, requireUnmetered: Boolean = false): coil.request.ImageRequest =
    coil.request.ImageRequest.Builder(context)
        .data(url)
        .memoryCachePolicy(coil.request.CachePolicy.DISABLED)
        .diskCachePolicy(coil.request.CachePolicy.DISABLED)
        .apply { if (requireUnmetered) tag(app.pulse.ui.media.UnmeteredChatPhotoRequest) }
        .build()

val LocalChatPhotoRepository = androidx.compose.runtime.staticCompositionLocalOf<app.pulse.domain.repository.PulseRepository?> { null }

/** On denial, leave the caller's initials artwork in place. */
@Composable
fun ProtectedGroupPhoto(room: String, path: String, label: String, modifier: Modifier = Modifier) {
    val repo = LocalChatPhotoRepository.current
    val epoch = app.pulse.ui.media.LocalChatPhotoSession.current
    val lifecycle = androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    val state by lifecycle.currentStateFlow.collectAsState()
    val foreground = state.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)
    val online by remember(repo, epoch) {
        repo?.observeConnected() ?: kotlinx.coroutines.flow.flowOf(false)
    }.collectAsState(initial = false)
    val bound = remember(repo, epoch, room, path, foreground, online) {
        if (foreground && epoch != null && repo != null && repo.attachmentSessionKey() == epoch) repo.boundGroupPhoto() else null
    }
    fun owns() = bound != null && epoch != null && bound.attachmentSessionKey() == epoch &&
        repo?.attachmentSessionKey() == epoch && lifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)
    var bitmap by remember(bound, room, path) { mutableStateOf<android.graphics.Bitmap?>(null) }
    var until by remember(bound, room, path) { mutableLongStateOf(0L) }
    val wakeJitter = (room.hashCode().toLong() and 0x7fffffffL) % 3_000L
    LaunchedEffect(bound, room, path, until) {
        if (until == 0L) return@LaunchedEffect
        kotlinx.coroutines.delay((until - android.os.SystemClock.elapsedRealtime()).coerceAtLeast(0L))
        bitmap = null
    }
    LaunchedEffect(bound, room, path) {
        val original = bound ?: return@LaunchedEffect
        if (!owns()) return@LaunchedEffect
        var reviewedAt = android.os.SystemClock.elapsedRealtime()
        val data = original.readGroupPhoto(room, path).getOrNull() ?: return@LaunchedEffect
        val image = kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.Default) {
            val bounds = android.graphics.BitmapFactory.Options().apply { inJustDecodeBounds = true }
            android.graphics.BitmapFactory.decodeByteArray(data, 0, data.size, bounds)
            if (bounds.outWidth !in 1..16_384 || bounds.outHeight !in 1..16_384 ||
                bounds.outWidth.toLong() * bounds.outHeight > 80_000_000L) null else {
                var stride = 1
                while (maxOf(bounds.outWidth, bounds.outHeight) / stride > 768) stride *= 2
                android.graphics.BitmapFactory.decodeByteArray(data, 0, data.size,
                    android.graphics.BitmapFactory.Options().apply { inSampleSize = stride })
            }
        }
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (!owns() || image == null || android.os.SystemClock.elapsedRealtime() >= reviewedAt + 30_000L)
            return@LaunchedEffect
        until = reviewedAt + 30_000L
        bitmap = image
        try {
            while (owns()) {
                val renew = reviewedAt + 20_000L + wakeJitter
                while (owns() && android.os.SystemClock.elapsedRealtime() < renew) {
                    kotlinx.coroutines.delay((renew - android.os.SystemClock.elapsedRealtime()).coerceIn(1L, 250L))
                }
                if (!owns() || bitmap == null) break
                val requestAt = android.os.SystemClock.elapsedRealtime()
                val renewed = original.confirmGroupPhoto(room, path).isSuccess
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (!renewed || !owns() || bitmap == null || android.os.SystemClock.elapsedRealtime() >= until) break
                reviewedAt = requestAt
                until = reviewedAt + 30_000L
            }
        } finally { bitmap = null }
    }
    bitmap?.takeIf { owns() && android.os.SystemClock.elapsedRealtime() < until }?.let {
        androidx.compose.foundation.Image(it.asImageBitmap(), label, modifier, contentScale = ContentScale.Crop)
    }
}

/** This is for ordinary photos only. View-once uses its own consumable route. */
@Composable
fun ReviewedChatPhoto(
    message: Message,
    requireUnmetered: Boolean,
    onFailure: () -> Unit,
    label: String,
    contentScale: ContentScale,
    modifier: Modifier = Modifier,
    onThumbnailDrawn: ((Boolean) -> Unit)? = null,
) {
    val repo = LocalChatPhotoRepository.current
    val epoch = app.pulse.ui.media.LocalChatPhotoSession.current
    val context = androidx.compose.ui.platform.LocalContext.current
    val binding = remember(repo, epoch, message.conversationId, message.id, message.imagePath) {
        repo?.takeIf { epoch != null && it.attachmentSessionKey() == epoch }?.boundChatPhoto()
    }
    val report by androidx.compose.runtime.rememberUpdatedState(onFailure)
    val aliveMessage by androidx.compose.runtime.rememberUpdatedState(message)
    val lifecycle = androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    val lifecycleState by lifecycle.currentStateFlow.collectAsState()
    val resumed = lifecycleState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)
    val room = message.conversationId
    val root = message.threadRootId
    val asset = message.imagePath
    val messageExpiry = message.expiresAtEpochMs
    fun owned() = binding != null && epoch != null && binding.attachmentSessionKey() == epoch &&
        repo?.attachmentSessionKey() == epoch && lifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED) &&
        !aliveMessage.viewOnce && !aliveMessage.isDeleted && aliveMessage.conversationId == room &&
        aliveMessage.id == message.id && aliveMessage.threadRootId == root && aliveMessage.imagePath == asset &&
        (aliveMessage.expiresAtEpochMs?.let { it > System.currentTimeMillis() } ?: true)
    var data by remember(binding, room, message.id, root, asset, messageExpiry, requireUnmetered, resumed) { mutableStateOf<ByteArray?>(null) }
    var until by remember(binding, room, message.id, root, asset, messageExpiry, requireUnmetered, resumed) { mutableLongStateOf(0L) }
    val jitter = (message.id.hashCode().toLong() and 0x7fffffffL) % 3_000L
    LaunchedEffect(binding, room, message.id, root, asset, messageExpiry, requireUnmetered, resumed, until) {
        if (until == 0L) return@LaunchedEffect
        kotlinx.coroutines.delay((until - android.os.SystemClock.elapsedRealtime()).coerceAtLeast(0L))
        if (data != null) { data = null; if (owned()) report() }
    }
    LaunchedEffect(binding, room, message.id, root, asset, messageExpiry, requireUnmetered, resumed) {
        if (!resumed) return@LaunchedEffect
        if (!owned() || binding == null) { report(); return@LaunchedEffect }
        val downloadAt = android.os.SystemClock.elapsedRealtime()
        val bytes = binding.downloadChatPhoto(message, requireUnmetered).getOrNull()
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (bytes == null) { if (owned()) report(); return@LaunchedEffect }
        val digest = kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.Default) {
            val bounds = android.graphics.BitmapFactory.Options().apply { inJustDecodeBounds = true }
            android.graphics.BitmapFactory.decodeByteArray(bytes, 0, bytes.size, bounds)
            if (bounds.outWidth !in 1..16_384 || bounds.outHeight !in 1..16_384 ||
                bounds.outWidth.toLong() * bounds.outHeight > 80_000_000L) null
            else java.security.MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }
        }
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (!owned()) return@LaunchedEffect
        if (digest == null || android.os.SystemClock.elapsedRealtime() >= downloadAt + 30_000L) {
            report(); return@LaunchedEffect
        }
        fun deadline(start: Long, serverExpiry: Long?): Long {
            val minWall = listOfNotNull(serverExpiry, aliveMessage.expiresAtEpochMs).minOrNull()
            val expires = minWall?.let {
                android.os.SystemClock.elapsedRealtime() + (it - System.currentTimeMillis()).coerceIn(0L, 30_000L)
            }
            return minOf(start + 30_000L, expires ?: Long.MAX_VALUE)
        }
        var reviewedAt = android.os.SystemClock.elapsedRealtime()
        val firstProof = binding.confirmChatPhoto(aliveMessage, bytes.size, digest)
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (!owned()) return@LaunchedEffect
        if (firstProof.isFailure) { report(); return@LaunchedEffect }
        val initialDeadline = deadline(reviewedAt, firstProof.getOrNull())
        if (initialDeadline <= android.os.SystemClock.elapsedRealtime()) { report(); return@LaunchedEffect }
        until = initialDeadline
        data = bytes
        try {
            while (owned() && data != null) {
                val renew = minOf(reviewedAt + 20_000L + jitter, until)
                while (owned() && data != null && android.os.SystemClock.elapsedRealtime() < renew) {
                    kotlinx.coroutines.delay((renew - android.os.SystemClock.elapsedRealtime()).coerceIn(1L, 250L))
                }
                if (!owned() || data == null || android.os.SystemClock.elapsedRealtime() >= until) break
                val sent = android.os.SystemClock.elapsedRealtime()
                val proof = binding.confirmChatPhoto(aliveMessage, bytes.size, digest)
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (!owned() || data == null || android.os.SystemClock.elapsedRealtime() >= until) break
                if (proof.isFailure) { data = null; report(); break }
                reviewedAt = sent
                until = deadline(sent, proof.getOrNull())
            }
        } finally {
            val expired = data != null && owned() && android.os.SystemClock.elapsedRealtime() >= until &&
                kotlinx.coroutines.currentCoroutineContext().isActive
            data = null
            if (expired) report()
        }
    }
    val visible = data?.takeIf { owned() && android.os.SystemClock.elapsedRealtime() < until }
    val request = remember(visible, context) {
        visible?.let {
            coil.request.ImageRequest.Builder(context).data(it)
                .memoryCachePolicy(coil.request.CachePolicy.DISABLED)
                .diskCachePolicy(coil.request.CachePolicy.DISABLED).crossfade(false).build()
        }
    }
    val publishDrawn by androidx.compose.runtime.rememberUpdatedState(onThumbnailDrawn)
    if (resumed && request != null && owned()) {
        // Report display success, not merely the presence of a request. A
        // remounted request or a retired image must release its old indicator.
        androidx.compose.runtime.DisposableEffect(request) { onDispose { publishDrawn?.invoke(false) } }
        coil.compose.AsyncImage(model = request, contentDescription = label, contentScale = contentScale,
            modifier = modifier, onSuccess = {
                if (owned() && android.os.SystemClock.elapsedRealtime() < until) publishDrawn?.invoke(true)
            }, onError = {
                publishDrawn?.invoke(false)
                if (owned()) report()
            })
    } else Box(modifier)
}

/** Private GIF presentation shares the same signed-account binding as chat photos. */
@Composable
fun ReviewedChatGif(message: Message, repository: app.pulse.domain.repository.PulseRepository? = LocalChatPhotoRepository.current) {
    val epoch = app.pulse.ui.media.LocalChatPhotoSession.current
    val bound = remember(repository, epoch, message.conversationId) {
        repository?.takeIf { epoch != null && it.attachmentSessionKey() == epoch }?.boundChatGif()
    }
    val rowFlow = remember(bound, message.conversationId, message.id) {
        bound?.observeMessage(message.conversationId, message.id) ?: kotlinx.coroutines.flow.flowOf(null)
    }
    val latest by rowFlow.collectAsState(initial = null)
    val root = message.threadRootId
    val threadFlow = remember(bound, message.conversationId, root) {
        if (bound == null) kotlinx.coroutines.flow.flowOf(false)
        else if (root == null) kotlinx.coroutines.flow.flowOf(true)
        else kotlinx.coroutines.flow.combine(bound.observeMessage(message.conversationId, root),
            bound.observeThreadAccessDenied(root)) { parent, denied ->
            !denied && app.pulse.domain.sync.threadRootAvailable(parent, message.conversationId, root)
        }
    }
    val threadAvailable by threadFlow.collectAsState(initial = root == null)
    fun current(): Boolean {
        val row = latest ?: return false
        return bound != null && epoch != null && bound.attachmentSessionKey() == epoch && threadAvailable &&
            row.id == message.id && row.conversationId == message.conversationId &&
            row.imagePath == message.imagePath && row.threadRootId == message.threadRootId &&
            row.expiresAtRaw == message.expiresAtRaw && !row.isDeleted && !row.viewOnce && !row.id.startsWith("local_")
    }
    if (bound == null || !current()) {
        Text("GIF unavailable")
        return
    }
    androidx.compose.runtime.key(bound, epoch, message.conversationId, message.id, message.threadRootId, message.imagePath,
        message.expiresAtRaw) {
        app.pulse.ui.media.GifPreview(
            key = message.id, remote = true,
            loadBytes = {
                check(current())
                bound.downloadReviewedChatGif(requireNotNull(latest)).getOrThrow().also { check(current()) }
            },
            confirmDisplay = { size, digest ->
                check(current())
                bound.confirmReviewedChatGif(requireNotNull(latest), size, digest).getOrThrow().also { check(current()) }
            },
        )
    }
}

/** Coil image bubble - fixed max size, tap opens the signed lightbox. */
@Composable
internal fun ImageBubble(
    message: Message,
    mine: Boolean,
    onOpen: () -> Unit,
    modifier: Modifier = Modifier,
) {
    val url = MediaSupport.mediaUrl(message.imagePath)
    val gif = app.pulse.core.media.AnuxeveGif.remotePath(message.imagePath)
    val shape = RoundedCornerShape(14.dp)
    Surface(
        shape = shape,
        color = if (mine) PulsePalette.EmeraldDeep.copy(alpha = 0.35f) else MaterialTheme.colorScheme.surface.copy(alpha = 0.6f),
        modifier = modifier,
    ) {
        Column(Modifier.padding(5.dp)) {
            if (gif != null) {
                ReviewedChatGif(message)
            } else if (message.viewOnce) {
                // Keep the existing sender-side view-once path separate from ordinary images.
                app.pulse.ui.media.ChatPhotoDownload(message.id+"|"+url) { restricted, failed ->
                    val context = androidx.compose.ui.platform.LocalContext.current
                    coil.compose.AsyncImage(model = remember(context, url, restricted) { chatPhotoRequest(context, url, restricted) },
                        onError = { failed() }, contentDescription = "View-once photo", contentScale = ContentScale.Crop,
                        modifier = Modifier.widthIn(max = 260.dp).aspectRatio(4f / 3f).clip(shape)
                            .background(MaterialTheme.colorScheme.surfaceVariant).clickable(onClick = onOpen))
                }
            } else if (message.id.startsWith("local_")) {
                Text("Photo pending")
            } else app.pulse.ui.media.ChatPhotoDownload(message.id+"|"+message.imagePath){ requireUnmetered, onFailure ->
                ReviewedChatPhoto(message, requireUnmetered, onFailure, message.body.ifBlank { "Photo" }, ContentScale.Crop,
                    Modifier.widthIn(max = 260.dp).aspectRatio(4f / 3f).clip(shape)
                        .background(MaterialTheme.colorScheme.surfaceVariant).clickable(onClick = onOpen))
            }
            if (message.body.isNotBlank()) {
                Spacer(Modifier.height(5.dp))
                Text(
                    message.body,
                    color = if (mine) Color.White else MaterialTheme.colorScheme.onSurface,
                    style = MaterialTheme.typography.bodyMedium,
                    modifier = Modifier.padding(horizontal = 7.dp, vertical = 2.dp),
                )
            }
        }
    }
}

/**
 * Dashed rounded border (draw-behind) - the view-once tombstone and the topic
 * "+" chip share the hand-drawn dashed stroke (Compose border() can't dash).
 */
internal fun Modifier.pulseDashedBorder(color: Color, width: Dp = 1.5.dp, cornerRadius: Dp = 12.dp): Modifier =
    drawBehind {
        val stroke = Stroke(width = width.toPx(), pathEffect = PathEffect.dashPathEffect(floatArrayOf(12f, 8f)))
        drawRoundRect(
            color = color,
            topLeft = Offset(stroke.width / 2, stroke.width / 2),
            size = Size(size.width - stroke.width, size.height - stroke.width),
            cornerRadius = CornerRadius(cornerRadius.toPx()),
            style = stroke,
        )
    }

/**
 * Wave 2 view-once GATE (spec §1 row 6, unopened leg): blurred Coil image +
 * darkened overlay + EyeOff + "Tap to view once". Tap consumes the photo
 * (repo.markMessageViewed fire-and-forget) and opens the lightbox instantly -
 * reveal is NOT gated on the POST (web parity).
 */
@Composable
internal fun ViewOnceGateBubble(
    imagePath: String?,
    mine: Boolean,
    onOpen: () -> Unit,
    modifier: Modifier = Modifier,
) {
    Surface(
        shape = RoundedCornerShape(14.dp),
        color = if (mine) PulsePalette.EmeraldDeep.copy(alpha = 0.35f) else MaterialTheme.colorScheme.surface.copy(alpha = 0.6f),
        modifier = modifier,
    ) {
        Box(Modifier.padding(5.dp)) {
            Box(
                Modifier
                    .widthIn(max = 260.dp)
                    .heightIn(min = 200.dp)
                    .aspectRatio(4f / 3f)
                    .clip(RoundedCornerShape(14.dp))
                    .background(MaterialTheme.colorScheme.surfaceVariant)
                    .clickable(onClick = onOpen),
            contentAlignment = Alignment.Center,
        ) {
            // Anti-leak gate (spec row 6): NO image is fetched/rendered at all
            // before consumption - a dark scrim + glyph instead of the web
            // blur (Modifier.blur no-ops below API 31; zero-leak beats parity).
            Box(Modifier.fillMaxSize().background(Color.Black.copy(alpha = 0.72f)))
            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                PulseEyeOff(tint = Color.White, modifier = Modifier.size(26.dp))
                    Spacer(Modifier.height(8.dp))
                    Text(
                        "Tap to view once",
                        color = Color.White,
                        style = MaterialTheme.typography.labelLarge,
                        fontWeight = FontWeight.SemiBold,
                        modifier = Modifier
                            .clip(RoundedCornerShape(999.dp))
                            .background(Color.White.copy(alpha = 0.18f))
                            .padding(horizontal = 12.dp, vertical = 5.dp),
                    )
                    Spacer(Modifier.height(4.dp))
                    Text(
                        "it disappears after opening",
                        color = Color.White.copy(alpha = 0.75f),
                        style = MaterialTheme.typography.labelSmall,
                    )
                }
            }
        }
    }
}

/**
 * Eye-off glyph drawn natively - material-icons-extended is deliberately off
 * the classpath (same reason as PulseCheckCheck in MessageSheets.kt).
 */
@Composable
internal fun PulseEyeOff(
    tint: Color,
    modifier: Modifier = Modifier,
    contentDescription: String? = null,
) {
    Canvas(modifier.semantics { if (contentDescription != null) this.contentDescription = contentDescription }) {
        val stroke = Stroke(width = size.width * 0.085f, cap = StrokeCap.Round)
        val cy = size.height / 2f
        val eye = Path().apply {
            moveTo(0f, cy)
            cubicTo(
                size.width * 0.25f, cy - size.height * 0.46f,
                size.width * 0.75f, cy - size.height * 0.46f,
                size.width, cy,
            )
            cubicTo(
                size.width * 0.75f, cy + size.height * 0.46f,
                size.width * 0.25f, cy + size.height * 0.46f,
                0f, cy,
            )
            close()
        }
        drawPath(eye, tint, style = stroke)
        drawCircle(tint, radius = size.width * 0.13f, center = Offset(size.width / 2f, cy), style = stroke)
        drawLine(
            tint,
            start = Offset(size.width * 0.12f, size.height * 0.88f),
            end = Offset(size.width * 0.88f, size.height * 0.12f),
            strokeWidth = size.width * 0.085f,
            cap = StrokeCap.Round,
        )
    }
}

/**
 * Wave 2 view-once BURN tombstone (spec §1 row 6 anti-replay hardening):
 * once viewedAt != null the row NEVER renders the image - no blurred original,
 * no lightbox entry, no preview fetch. Dashed placeholder only.
 */
@Composable
internal fun BurnedPhotoBubble(modifier: Modifier = Modifier) {
    Surface(
        shape = RoundedCornerShape(14.dp),
        color = MaterialTheme.colorScheme.surface.copy(alpha = 0.45f),
        modifier = modifier,
    ) {
        Box(
            Modifier
                .size(width = 168.dp, height = 190.dp)
                .pulseDashedBorder(MaterialTheme.colorScheme.onSurfaceVariant.copy(alpha = 0.6f)),
            contentAlignment = Alignment.Center,
        ) {
            Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(8.dp)) {
                PulseEyeOff(
                    tint = MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.size(26.dp),
                )
                Text(
                    "Photo opened",
                    style = MaterialTheme.typography.labelLarge,
                    fontWeight = FontWeight.SemiBold,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                Text(
                    "gone forever",
                    style = MaterialTheme.typography.labelSmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant.copy(alpha = 0.75f),
                )
            }
        }
    }
}

/** Document bubble - icon, name, human size, tap → download + open. */
@Composable
internal fun FileBubble(
    message: Message,
    mine: Boolean,
    downloading: Boolean,
    onOpen: () -> Unit,
    modifier: Modifier = Modifier,
) {
    val contentColor = if (mine) Color.White else MaterialTheme.colorScheme.onSurface
    Surface(
        shape = RoundedCornerShape(12.dp),
        color = if (mine) Color.White.copy(alpha = 0.16f) else MaterialTheme.colorScheme.surface.copy(alpha = 0.72f),
        modifier = modifier.clickable(enabled = message.filePath != null, onClick = onOpen),
    ) {
        Row(
            Modifier.padding(10.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(10.dp),
        ) {
            Box(
                Modifier
                    .size(38.dp)
                    .clip(RoundedCornerShape(10.dp))
                    .background(
                        if (mine) {
                            SolidColor(Color.White.copy(alpha = 0.18f))
                        } else {
                            Brush.linearGradient(listOf(PulsePalette.Emerald.copy(alpha = 0.16f), PulsePalette.Teal.copy(alpha = 0.16f)))
                        },
                    ),
                contentAlignment = Alignment.Center,
            ) {
                Icon(PulseIcons.File, contentDescription = "Document", tint = contentColor, modifier = Modifier.size(20.dp))
            }
            Column(Modifier.weight(1f, fill = false).widthIn(min = 120.dp)) {
                Text(
                    message.fileName ?: message.body.ifBlank { "Document" },
                    color = contentColor,
                    style = MaterialTheme.typography.bodyMedium,
                    fontWeight = FontWeight.SemiBold,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(5.dp)) {
                    val size = PulseMedia.humanFileSize(message.fileSize)
                    if (size.isNotEmpty()) {
                        Text(
                            size,
                            style = MaterialTheme.typography.labelSmall,
                            color = if (mine) Color.White.copy(alpha = 0.75f) else MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                    Icon(
                        PulseIcons.Download,
                        contentDescription = if (downloading) "Downloading" else "Download",
                        tint = if (downloading) PulsePalette.Amber else contentColor.copy(alpha = 0.6f),
                        modifier = Modifier.size(12.dp),
                    )
                    if (downloading) {
                        Text(
                            "Saving…",
                            style = MaterialTheme.typography.labelSmall,
                            color = if (mine) Color.White.copy(alpha = 0.75f) else MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                }
            }
        }
    }
}

/**
 * Fullscreen lightbox - black stage, tap-dismiss, caption below (spec D.4).
 * D32 (R1-W2H): pinch-to-zoom + pan on the image (scale clamped 1f…5f, pan
 * clamped to the stage so the photo can't be flung off-screen), double-tap
 * resets to 1x, background tap still dismisses - but ONLY at 1x, so a zoom
 * session never ends on a stray tap. The scrim stays.
 *
 * Section 13 item 11 - this viewer is a Dialog and therefore owns a SEPARATE
 * window: [androidx.compose.ui.window.DialogProperties.securePolicy] with
 * `Inherit` only covers the view-once case (SecureOn), and the activity
 * window's FLAG_SECURE does not reach a dialog window. [secure] carries the
 * SAME room screen-privacy state the room surface leases with, and the
 * dialog window holds its own lease (shared refcount registry) while the
 * photo is on screen.
 */
/** A pause or retired Compose visit ends this lease, even if the view later resumes. */
class ViewOncePresentation internal constructor(
    private val lifecycle: androidx.lifecycle.Lifecycle,
    private val eligible: () -> Boolean,
) {
    private val revision = java.util.concurrent.atomic.AtomicLong()
    internal fun retire() { revision.incrementAndGet() }
    fun capture(): () -> Boolean {
        val owned = revision.get()
        return {
            revision.get() == owned && lifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED) && eligible()
        }
    }
}

@Composable
fun rememberViewOncePresentation(visit: Any, isEligible: Boolean): ViewOncePresentation {
    val lifecycle = androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    val eligible = androidx.compose.runtime.rememberUpdatedState(isEligible)
    val gate = remember(visit, lifecycle) { ViewOncePresentation(lifecycle) { eligible.value } }
    LaunchedEffect(gate, isEligible) { if (!isEligible) gate.retire() }
    androidx.compose.runtime.DisposableEffect(gate, lifecycle) {
        val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == androidx.lifecycle.Lifecycle.Event.ON_PAUSE) gate.retire()
        }
        lifecycle.addObserver(observer)
        onDispose { gate.retire(); lifecycle.removeObserver(observer) }
    }
    return gate
}

@Composable
fun ImageLightbox(
    message: Message,
    secure: Boolean,
    oncePhoto: app.pulse.domain.repository.ViewedOncePhoto? = null,
    onDismiss: () -> Unit,
) {
    val dismiss = androidx.compose.runtime.rememberUpdatedState(onDismiss)
    val appearance = app.pulse.ui.LocalPulseUiTheme.current
    val botanical = appearance.isSeasonal
    val lifecycle = androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    val session = app.pulse.ui.media.LocalChatPhotoSession.current
    val openedSession = remember(message.id) { session }
    var onceBitmap by remember(oncePhoto) { mutableStateOf<android.graphics.Bitmap?>(null) }
    LaunchedEffect(oncePhoto, message.id) {
        if (!message.viewOnce) return@LaunchedEffect
        val opening = oncePhoto?.takeIf { it.message.id == message.id && it.isCurrent() }
        if (opening == null) { dismiss.value(); return@LaunchedEffect }
        val image = kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.Default) {
            val bytes = opening.bytes
            val bounds = android.graphics.BitmapFactory.Options().apply { inJustDecodeBounds = true }
            android.graphics.BitmapFactory.decodeByteArray(bytes, 0, bytes.size, bounds)
            if (bounds.outWidth !in 1..8192 || bounds.outHeight !in 1..8192 ||
                bounds.outWidth.toLong() * bounds.outHeight > 25_000_000L) null else {
                var stride = 1
                while (maxOf(bounds.outWidth, bounds.outHeight) / stride > 2560) stride *= 2
                android.graphics.BitmapFactory.decodeByteArray(bytes, 0, bytes.size,
                    android.graphics.BitmapFactory.Options().apply { inSampleSize = stride })
            }
        }
        if (image == null || !opening.isCurrent()) { dismiss.value(); return@LaunchedEffect }
        onceBitmap = image
        while (opening.isCurrent() && lifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED))
            kotlinx.coroutines.delay(200)
        onceBitmap = null
        dismiss.value()
    }
    androidx.compose.runtime.DisposableEffect(lifecycle, message.id, message.viewOnce) {
        val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == androidx.lifecycle.Lifecycle.Event.ON_STOP ||
                (message.viewOnce && event == androidx.lifecycle.Lifecycle.Event.ON_PAUSE)) dismiss.value()
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer) }
    }
    if (!message.viewOnce && (session == null || openedSession != session)) {
        androidx.compose.runtime.LaunchedEffect(message.id) { dismiss.value() }
        return
    }
    androidx.compose.runtime.LaunchedEffect(message.id, message.expiresAtEpochMs) {
        val deadline = message.expiresAtEpochMs ?: return@LaunchedEffect
        while (true) {
            val remaining = deadline - System.currentTimeMillis()
            if (remaining <= 0L) { dismiss.value(); break }
            kotlinx.coroutines.delay(remaining.coerceAtMost(30_000L))
        }
    }
    var scale by remember { mutableFloatStateOf(1f) }
    var offsetX by remember { mutableFloatStateOf(0f) }
    var offsetY by remember { mutableFloatStateOf(0f) }
    var stageSize by remember { mutableStateOf(IntSize.Zero) }

    Dialog(
        onDismissRequest = onDismiss,
        properties = DialogProperties(usePlatformDefaultWidth = false,
            securePolicy = if (message.viewOnce) androidx.compose.ui.window.SecureFlagPolicy.SecureOn
                else androidx.compose.ui.window.SecureFlagPolicy.Inherit),
    ) {
        // Section 13 item 11 - the media viewer's own dialog window is leased
        // with the room's screen-privacy state (view-once stays SecureOn).
        app.pulse.ui.security.SecureDialogWindowProtection(secure || message.viewOnce)
        Box(
            Modifier
                .fillMaxSize()
                .onSizeChanged { stageSize = it }
                .background(Color.Black.copy(alpha = 0.96f))
                // Scrim taps dismiss only at 1x; double-tap always resets.
                // The image's transform detector consumes pinch/drag events,
                // so clean taps reach this detector unconsumed.
                .pointerInput(Unit) {
                    detectTapGestures(
                        onTap = { if (scale == 1f) onDismiss() },
                        onDoubleTap = {
                            scale = 1f
                            offsetX = 0f
                            offsetY = 0f
                        },
                    )
                }
                .padding(12.dp),
            contentAlignment = Alignment.Center,
        ) {
            val photoModifier = Modifier
                        .fillMaxSize()
                        .clip(RoundedCornerShape(8.dp))
                        .graphicsLayer(
                            scaleX = scale,
                            scaleY = scale,
                            translationX = offsetX,
                            translationY = offsetY,
                        )
                        .pointerInput(Unit) {
                            detectTransformGestures { _, pan, zoom, _ ->
                                val next = (scale * zoom).coerceIn(1f, 5f)
                                scale = next
                                if (next > 1f) {
                                    // Pan lives only while zoomed, clamped to the
                                    // overflow each scale step makes visible.
                                    val boundX = stageSize.width * (next - 1f) / 2f
                                    val boundY = stageSize.height * (next - 1f) / 2f
                                    offsetX = (offsetX + pan.x).coerceIn(-boundX, boundX)
                                    offsetY = (offsetY + pan.y).coerceIn(-boundY, boundY)
                                } else {
                                    offsetX = 0f
                                    offsetY = 0f
                                }
                            }
                        }
            if (message.viewOnce) {
                val image = onceBitmap
                if (oncePhoto?.isCurrent() == true && image != null) {
                    androidx.compose.foundation.Image(image.asImageBitmap(), "One-time photo",
                        contentScale = ContentScale.Fit, modifier = photoModifier)
                }
            } else {
                app.pulse.ui.media.ChatPhotoDownload(message.id + "|" + message.imagePath, explicitOpen = true) { _, onFailure ->
                    ReviewedChatPhoto(message, false, onFailure, message.body.ifBlank { "Photo" }, ContentScale.Fit, photoModifier)
                }
            }
            Box(Modifier.align(Alignment.TopEnd).safeDrawingPadding()) {
                IconButton(
                    onClick = onDismiss,
                    modifier = Modifier
                        .size(48.dp)
                        .clip(CircleShape)
                        .background(if (botanical) appearance.pageBaseDark else Color.Black.copy(alpha = 0.70f))
                        .border(1.dp, if (botanical) appearance.accentDark.copy(alpha = 0.52f) else Color.White.copy(alpha = 0.42f), CircleShape),
                ) {
                    Icon(
                        PulseIcons.X,
                        contentDescription = "Close photo",
                        tint = if (botanical) appearance.accentDark else Color.White,
                        modifier = Modifier.size(18.dp),
                    )
                }
            }
            if (message.body.isNotBlank()) {
                Text(
                    message.body,
                    color = Color.White.copy(alpha = 0.9f),
                    style = MaterialTheme.typography.bodyMedium,
                    maxLines = 3,
                    overflow = TextOverflow.Ellipsis,
                    modifier = Modifier
                        .align(Alignment.BottomCenter)
                        .padding(bottom = 28.dp)
                        .clip(RoundedCornerShape(10.dp))
                        .background(Color.Black.copy(alpha = 0.55f))
                        .padding(horizontal = 12.dp, vertical = 6.dp),
                )
            }
        }
    }
}
