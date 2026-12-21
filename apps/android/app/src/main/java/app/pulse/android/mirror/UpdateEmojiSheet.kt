package app.pulse.android.mirror

import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.lazy.grid.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.platform.LocalSoftwareKeyboardController
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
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

private fun matchingUpdateEmoji(query:String):List<Pair<String,String>>{
    val term=query.trim()
    return updateEmojiOptions.filter{(symbol,name)->name.contains(term,ignoreCase=true) || symbol.contains(term)}
}

@Composable
internal fun UpdateEmojiSheet(close:()->Unit,pick:(String)->Unit) {
    var query by remember { mutableStateOf("") }
    val filtered=remember(query){matchingUpdateEmoji(query)}
    val grid=rememberLazyGridState()
    val dismiss by rememberUpdatedState(close)
    val surfaceShape=RoundedCornerShape(24.dp)
    Dialog(
        onDismissRequest=close,
        properties=DialogProperties(usePlatformDefaultWidth=false,decorFitsSystemWindows=false),
    ){
        // This dialog owns its cutout, bars and IME together. Use a union,
        // not a second keyboard/navigation padding under an already inset sheet.
        BoxWithConstraints(
            Modifier.fillMaxSize().windowInsetsPadding(WindowInsets.safeDrawing.union(WindowInsets.ime))
                .padding(horizontal=12.dp,vertical=8.dp),
            contentAlignment=Alignment.BottomCenter,
        ){
            Box(Modifier.matchParentSize().pointerInput(Unit){detectTapGestures(onTap={dismiss()})})
            val keyboard=LocalSoftwareKeyboardController.current
            val focus=LocalFocusManager.current
            val type=LocalDensity.current.fontScale
            val cell=if(type>1.3f)60.dp else 50.dp
            // Below this, give even a one-row IME viewport to the scrolling content.
            val pinnedHeader=maxHeight >= if(type>1.3f)152.dp else 116.dp
            LaunchedEffect(query){grid.scrollToItem(0)}
            Surface(
                modifier=Modifier.widthIn(max=424.dp).fillMaxWidth()
                    .heightIn(max=maxHeight.coerceAtMost(516.dp))
                    .semantics { paneTitle="Emoji" }
                    // The neutral sheet itself owns blank-space taps, not the scrim.
                    .pointerInput(Unit){awaitPointerEventScope{while(true)awaitPointerEvent()}},
                shape=surfaceShape,color=MaterialTheme.colorScheme.surface,
            ){
                Column(Modifier.fillMaxWidth()){
                    if(pinnedHeader)EmojiSheetHeader(close)
                    LazyVerticalGrid(
                        columns=GridCells.Adaptive(cell),state=grid,
                        modifier=Modifier.fillMaxWidth().weight(1f,fill=false),
                        contentPadding=PaddingValues(start=12.dp,end=12.dp,top=2.dp,bottom=12.dp),
                        horizontalArrangement=Arrangement.spacedBy(4.dp),
                        verticalArrangement=Arrangement.spacedBy(4.dp),
                    ){
                        if(!pinnedHeader)item(key="title",span={GridItemSpan(maxLineSpan)}){EmojiSheetHeader(close, inGrid=true)}
                        item(key="search",span={GridItemSpan(maxLineSpan)}){
                            OutlinedTextField(
                                value=query,onValueChange={query=it},singleLine=true,label={Text("Search emoji")},
                                modifier=Modifier.fillMaxWidth(),
                                keyboardOptions=KeyboardOptions(imeAction=ImeAction.Done),
                                keyboardActions=KeyboardActions(onDone={focus.clearFocus();keyboard?.hide()}),
                            )
                        }
                        if(filtered.isEmpty())item(key="empty",span={GridItemSpan(maxLineSpan)}){
                            Text("No matching emoji.",modifier=Modifier.padding(vertical=8.dp)
                                .semantics{liveRegion=LiveRegionMode.Polite},style=MaterialTheme.typography.bodyMedium)
                        }
                        items(filtered,key={it.second}){(symbol,name)->
                            TextButton(onClick={pick(symbol)},contentPadding=PaddingValues(0.dp),
                                modifier=Modifier.heightIn(min=48.dp).semantics{contentDescription=name}){
                                Text(symbol,fontSize=24.sp)
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun EmojiSheetHeader(close:()->Unit,inGrid:Boolean=false){
    Row(Modifier.fillMaxWidth().heightIn(min=48.dp)
        .padding(start=if(inGrid)4.dp else 16.dp,end=if(inGrid)0.dp else 4.dp),
        verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(8.dp)){
        Text("Emoji",style=MaterialTheme.typography.titleMedium,fontWeight=FontWeight.SemiBold,
            modifier=Modifier.weight(1f).semantics{heading()})
        TextButton(onClick=close,modifier=Modifier.heightIn(min=48.dp)){Text("Close")}
    }
}
