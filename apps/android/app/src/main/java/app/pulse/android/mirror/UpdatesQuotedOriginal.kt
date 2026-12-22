package app.pulse.android.mirror

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.UpdateQuoteTarget
import app.pulse.protocol.UpdateQuotedSource
import kotlinx.coroutines.delay

@Composable
internal fun UpdatesQuotedOriginal(reader:PulseRepository,target:UpdateQuoteTarget,onClose:()->Unit){
    key(reader,target){
        var source by remember{mutableStateOf<UpdateQuotedSource?>(null)}
        var failed by remember{mutableStateOf(false)}
        var retry by remember{mutableIntStateOf(0)}
        LaunchedEffect(retry){
            source=null;failed=false
            while(reader.attachmentSessionKey()!=null){
                val result=reader.readQuotedUpdate(target)
                if(reader.attachmentSessionKey()==null){source=null;return@LaunchedEffect}
                val confirmed=result.getOrNull()
                if(confirmed==null){source=null;failed=true;return@LaunchedEffect}
                source=confirmed;delay(45_000)
            }
        }
        AlertDialog(onDismissRequest=onClose,title={Text("Original update")},text={
            Column(Modifier.fillMaxWidth().verticalScroll(rememberScrollState()),verticalArrangement=Arrangement.spacedBy(8.dp)){
                val current=source
                if(current!=null){
                    Text(current.author.name,fontWeight=FontWeight.Bold)
                    Text(if(current.audience=="public")"Public" else "Connections",style=MaterialTheme.typography.labelSmall)
                    if(current.body.isNotEmpty())MirrorEmojiText(current.body)
                    if(current.media.isNotEmpty())ReaderMedia(reader,current.media)
                }else if(failed){Text("The original could not be confirmed. No saved copy is shown.")
                    TextButton(onClick={retry++}){Text("Check again")}}
                else LinearProgressIndicator(Modifier.fillMaxWidth())
            }
        },confirmButton={TextButton(onClick=onClose){Text("Back to feed")}})
    }
}
