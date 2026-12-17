package app.pulse.android.mirror

import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import app.pulse.domain.model.Message
import app.pulse.protocol.PulseWave7Logic
import app.pulse.ui.media.ExplosiveLetters
import app.pulse.ui.media.MagicGestureMessage

/** Visual-only reveal; the message still uses ordinary text transport. */
@Composable
internal fun AnuxeveInteractiveMessage(id:String,content:String,magic:Boolean,color:Color,mine:Boolean,
                                      expiresAtMs:Long?=null,compactThread:Boolean=false,
                                      magicRecipientReaderAllowed:(()->Boolean)?=null,onRoomStage:(Boolean)->Unit={}){
    if (magic) {
        MagicGestureMessage(id, content, color, expiresAtMs, preciseThread = compactThread,
            recipientReaderAllowed = if (mine) null else magicRecipientReaderAllowed)
    } else {
        // Mirror room and thread already supply the exact signed reader used by Magic.
        // Direct draft auditions call ExplosiveLetters separately and stay ungated.
        ExplosiveLetters(id, content, mine, color, expiresAtMs, compactThread = compactThread,
            recipientReaderAllowed = if (mine) null else magicRecipientReaderAllowed ?: { false },
            onRoomStage = onRoomStage)
    }
}

internal fun interactiveMessageEffect(message: Message): String? {
    if (message.kind != Message.Kind.TEXT || message.isDeleted || message.viewOnce ||
        (message.expiresAtEpochMs?.let { it <= System.currentTimeMillis() } == true)) return null
    return PulseWave7Logic.receiptBoundEffect(message.payload)
}
