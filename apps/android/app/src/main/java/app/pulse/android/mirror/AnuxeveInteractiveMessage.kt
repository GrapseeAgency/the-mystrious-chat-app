package app.pulse.android.mirror

import app.pulse.ui.media.EmojiBurstStyle

import app.pulse.ui.media.ExplosiveLetters
import app.pulse.ui.media.MagicGestureMessage
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import app.pulse.domain.model.Message
import app.pulse.protocol.EffectPayloadDto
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

@Composable
internal fun AnuxeveWhisperline(content: String, ink: Color) {
    Column(verticalArrangement = Arrangement.spacedBy(4.dp),
        modifier = Modifier.border(1.dp, ink.copy(alpha = .26f), RoundedCornerShape(10.dp)).padding(9.dp)) {
        Text("Whisperline", color = ink, fontSize = 11.sp)
        Text(content, color = ink, fontSize = 15.sp, lineHeight = 20.sp)
    }
}
