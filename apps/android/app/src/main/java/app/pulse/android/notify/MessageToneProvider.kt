package app.pulse.android.notify

import android.content.ContentProvider
import android.content.ContentValues
import android.content.Context
import android.content.res.AssetFileDescriptor
import android.database.Cursor
import android.net.Uri
import app.pulse.android.R
import app.pulse.domain.notify.MessageSoundPack

/**
 * Stable URIs for Android notification channels. Only the two public bundled
 * tones are served; no files, user content, parameters, imports or writes.
 */
class MessageToneProvider : ContentProvider() {
    override fun onCreate() = true

    private fun resource(uri: Uri): Int? {
        val ctx = context ?: return null
        return when (uri) {
            address(ctx, MessageSoundPack.WOODLAND) -> R.raw.pulse_message_woodland
            address(ctx, MessageSoundPack.RAINDROP) -> R.raw.pulse_message_raindrop
            else -> null
        }
    }

    override fun getType(uri: Uri) = if (resource(uri) != null) "audio/wav" else null

    override fun openAssetFile(uri: Uri, mode: String): AssetFileDescriptor {
        val res = resource(uri)
        if (mode != "r" || res == null) throw java.io.FileNotFoundException()
        return requireNotNull(context).resources.openRawResourceFd(res)
            ?: throw java.io.FileNotFoundException()
    }

    override fun query(uri: Uri, projection: Array<out String>?, selection: String?,
                       selectionArgs: Array<out String>?, sortOrder: String?): Cursor? = null
    override fun insert(uri: Uri, values: ContentValues?): Uri? = throw UnsupportedOperationException()
    override fun delete(uri: Uri, selection: String?, selectionArgs: Array<out String>?): Int =
        throw UnsupportedOperationException()
    override fun update(uri: Uri, values: ContentValues?, selection: String?, selectionArgs: Array<out String>?): Int =
        throw UnsupportedOperationException()

    companion object {
        internal fun address(context: Context, pack: MessageSoundPack): Uri? =
            if (pack == MessageSoundPack.SYSTEM) null else Uri.Builder()
                .scheme("content").authority(context.packageName + ".message-tones")
                .appendPath(pack.id + ".wav").build()
    }
}
