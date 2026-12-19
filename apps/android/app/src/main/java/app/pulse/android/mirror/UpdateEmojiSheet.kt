package app.pulse.android.mirror

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.grid.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.*
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

/** Uses the device's Unicode glyphs. No sprite download, analytics, or recent-pick storage. */
private val updateEmojiOptions=listOf(
    "😀" to "Grinning face",
    "😄" to "Smiling face",
    "😂" to "Tears of joy",
    "🥹" to "Holding back tears",
    "😊" to "Blushing smile",
    "😍" to "Heart eyes",
    "🥰" to "Face with hearts",
    "😎" to "Sunglasses",
    "🤔" to "Thinking",
    "🫠" to "Melting face",
    "🥳" to "Party face",
    "😮" to "Surprised",
    "❤️" to "Red heart",
    "💙" to "Blue heart",
    "💛" to "Yellow heart",
    "🧡" to "Orange heart",
    "🤍" to "White heart",
    "💔" to "Broken heart",
    "👍" to "Thumbs up",
    "👏" to "Clapping hands",
    "🙌" to "Raised hands",
    "🙏" to "Folded hands",
    "🤝" to "Handshake",
    "👋" to "Wave",
    "✨" to "Sparkles",
    "🔥" to "Fire",
    "🎉" to "Celebration",
    "⭐" to "Star",
    "🌻" to "Sunflower",
    "🌙" to "Moon",
    "☕" to "Coffee",
    "💡" to "Idea",
    "🎵" to "Music",
    "📷" to "Camera",
    "🌈" to "Rainbow",
    "🌊" to "Wave of water"
)

@Composable
internal fun UpdateEmojiSheet(close:()->Unit,pick:(String)->Unit) {
    var query by remember {mutableStateOf("")}
    val found=remember(query){updateEmojiOptions.filter{(symbol,name)->name.contains(query.trim(),ignoreCase=true) || symbol.contains(query.trim())}}
    AlertDialog(onDismissRequest=close,title={Text("Emoji")},text={
        Column(verticalArrangement=Arrangement.spacedBy(8.dp)) {
            OutlinedTextField(value=query,onValueChange={query=it},singleLine=true,label={Text("Search emoji")},modifier=Modifier.fillMaxWidth())
            if(found.isEmpty())Text("No matching emoji.")
            else LazyVerticalGrid(columns=GridCells.Adaptive(48.dp),modifier=Modifier.fillMaxWidth().heightIn(max=300.dp)) {
                items(found,key={it.second}){(symbol,name)->
                    TextButton(onClick={pick(symbol)},contentPadding=PaddingValues(0.dp),
                        modifier=Modifier.heightIn(min=48.dp).semantics{contentDescription=name}){Text(symbol,fontSize=25.sp)}
                }
            }
        }
    },confirmButton={TextButton(onClick=close){Text("Close")}})
}
