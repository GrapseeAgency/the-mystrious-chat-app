package app.pulse.ui.media

import android.graphics.Bitmap
import android.graphics.BitmapFactory
import androidx.compose.foundation.Image
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.sync.Semaphore
import kotlinx.coroutines.sync.withPermit
import kotlinx.coroutines.withContext

class SignedAvatarLoader(
    val isCurrent: () -> Boolean,
    val read: suspend (subject: String?, asset: String) -> ByteArray?,
    val cover: suspend (subject: String, asset: String) -> ByteArray?,
)

val LocalSignedAvatarLoader = staticCompositionLocalOf<SignedAvatarLoader?> { null }
private val avatarSlots = Semaphore(6)
private val avatarFile = Regex("[a-f0-9]{32}[.](jpg|png|webp)")

/** Draw over the caller's initials only while this mount owns the signed read. */
@Composable
fun ReviewedProfileAvatarPhoto(path: String?, subject: String?, label: String?, modifier: Modifier = Modifier) {
    ReviewedProfilePhoto(path, subject, label, modifier, isCover = false)
}

@Composable
fun ReviewedProfileCoverPhoto(path: String, subject: String, label: String?, modifier: Modifier = Modifier) {
    ReviewedProfilePhoto(path, subject, label, modifier, isCover = true)
}

@Composable
private fun ReviewedProfilePhoto(path: String?, subject: String?, label: String?, modifier: Modifier, isCover: Boolean) {
    val file = path?.removePrefix("/api/uploads/")?.takeIf(avatarFile::matches) ?: return
    val loader = LocalSignedAvatarLoader.current ?: return
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsState()
    val foreground = phase.isAtLeast(Lifecycle.State.RESUMED)
    fun owns() = lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) && loader.isCurrent()

    var bitmap by remember(loader, subject, file, foreground, isCover) { mutableStateOf<Bitmap?>(null) }
    LaunchedEffect(loader, subject, file, foreground, isCover) {
        if (!foreground || !owns()) return@LaunchedEffect
        val bytes = avatarSlots.withPermit {
            if (!owns()) null else if (isCover) subject?.let { loader.cover(it, file) } else loader.read(subject, file)
        } ?: return@LaunchedEffect
        if (!owns()) return@LaunchedEffect
        val decoded = withContext(Dispatchers.Default) {
            val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
            BitmapFactory.decodeByteArray(bytes, 0, bytes.size, bounds)
            if (bounds.outWidth !in 1..8192 || bounds.outHeight !in 1..8192 ||
                bounds.outWidth.toLong() * bounds.outHeight > 25_000_000L) null
            else {
                var stride = 1
                while (maxOf(bounds.outWidth, bounds.outHeight) / stride > (if (isCover) 2048 else 512)) stride *= 2
                BitmapFactory.decodeByteArray(bytes, 0, bytes.size, BitmapFactory.Options().apply { inSampleSize = stride })
            }
        }
        coroutineContext.ensureActive()
        if (!owns() || decoded == null) return@LaunchedEffect
        bitmap = decoded
        while (owns()) delay(250)
        bitmap = null
    }
    bitmap?.takeIf { foreground && owns() }?.let {
        Image(it.asImageBitmap(), label, modifier, contentScale = ContentScale.Crop)
    }
}
