package app.pulse.android

import android.content.ClipData
import android.content.Context
import android.content.Intent
import android.graphics.Typeface
import android.os.Parcel
import android.text.SpannableString
import android.text.Spanned
import android.text.style.StyleSpan
import android.net.Uri
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class ShareInGrantTest {
    @Test fun styledSystemTextSurvivesTheActualAndroidIntentAndPlainTextHandoff() {
        val text = "বাংলা 👋\nChoose a chat; nothing sent."
        val styled = SpannableString(text).apply {
            setSpan(StyleSpan(Typeface.BOLD), 0, 5, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)
        }
        val input = Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, styled)
        val parcel = Parcel.obtain()
        val received = try {
            input.writeToParcel(parcel, 0)
            parcel.setDataPosition(0)
            Intent.CREATOR.createFromParcel(parcel)
        } finally {
            parcel.recycle()
        }

        // This is why the old receiver incorrectly said there was nothing to share.
        assertTrue(received.getCharSequenceExtra(Intent.EXTRA_TEXT) is Spanned)
        assertNull(received.getStringExtra(Intent.EXTRA_TEXT))
        val decoded = ShareInActivity.incomingPlainText(received)
        assertEquals(text, decoded)

        val context: Context = ApplicationProvider.getApplicationContext()
        val forwarded = ShareInActivity.forwardIntent(context, decoded, null)
        assertEquals(ShareInActivity.ACTION_SHARE_IN, forwarded.action)
        assertEquals(text, forwarded.getStringExtra(ShareInActivity.EXTRA_SHARE_TEXT))
        assertNull(ShareInActivity.forwardedStream(forwarded))
    }

    @Test fun plainTextRemainsLosslessAndUnsupportedTextSharingShapesStayExcluded() {
        val text = "  Plain shared text \n"
        val source = Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, text)
        assertEquals(text, ShareInActivity.incomingPlainText(source))
        assertNull(ShareInActivity.incomingPlainText(Intent(source).setType("text/html")))
        assertNull(ShareInActivity.incomingPlainText(Intent(source).setAction(Intent.ACTION_SEND_MULTIPLE)))
        assertNull(ShareInActivity.incomingPlainText(Intent(Intent.ACTION_SEND).setType("text/plain")))
    }

    @Test fun imageHandoffCarriesItsReadGrantAndRejectsUnrelatedOrPrivateFileUris() {
        val context: Context = ApplicationProvider.getApplicationContext()
        val uri = Uri.parse("content://photo-provider/shared/image")
        val intent = ShareInActivity.forwardIntent(context, null, uri)
        assertEquals(uri, intent.clipData!!.getItemAt(0).uri)
        assertEquals(uri, ShareInActivity.forwardedStream(intent))
        intent.flags = intent.flags and Intent.FLAG_GRANT_READ_URI_PERMISSION.inv()
        assertNull(ShareInActivity.forwardedStream(intent))
        intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        intent.clipData = ClipData.newRawUri("other", Uri.parse("content://photo-provider/other"))
        assertNull(ShareInActivity.forwardedStream(intent))
        assertNull(ShareInActivity.forwardedStream(ShareInActivity.forwardIntent(context, null, Uri.parse("file:///data/private/photo.jpg"))))
    }
}
