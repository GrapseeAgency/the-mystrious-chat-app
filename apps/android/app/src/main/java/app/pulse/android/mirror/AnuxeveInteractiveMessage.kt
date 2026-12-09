package app.pulse.android.mirror

import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import app.pulse.domain.model.Message
import app.pulse.protocol.EffectPayloadDto
import app.pulse.ui.media.EmojiBurstStyle
import app.pulse.ui.media.ExplosiveLetters
import app.pulse.ui.media.MagicGestureMessage
import kotlinx.serialization.json.Json

/** Visual-only reveal; the message still uses ordinary text transport. */
@Composable
internal fun AnuxeveInteractiveMessage(id:String,content:String,magic:Boolean,color:Color,mine:Boolean){
    if (magic) {
        MagicGestureMessage(id, content, color)
    } else {
        ExplosiveLetters(id, content, mine, color)
    }
}

internal fun interactiveMessageEffect(message: Message): String? {
    if (message.kind != Message.Kind.TEXT || message.isDeleted || message.viewOnce ||
        (message.expiresAtEpochMs?.let { it <= System.currentTimeMillis() } == true)) return null
    val raw = message.payload ?: return null
    return runCatching { Json.decodeFromString(EffectPayloadDto.serializer(), raw).effect }
        .getOrNull()?.takeIf { it == "magic" || it == "explosive" || it == EmojiBurstStyle.Wire || it == MirrorMessageEffect.WHISPERLINE.wire }
}
