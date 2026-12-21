package app.pulse.android.mirror

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.UpdateQuoteTarget
import app.pulse.protocol.UpdateQuotedSource
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.withTimeoutOrNull

@Composable
internal fun UpdatesQuotedOriginal(reader:PulseRepository,target:UpdateQuoteTarget,onClose:()->Unit){
    val owner=reader.attachmentSessionKey()
    key(reader,target,owner){
        var source by remember{mutableStateOf<UpdateQuotedSource?>(null)}
        var failed by remember{mutableStateOf(false)}
        var retry by remember{mutableIntStateOf(0)}
        LaunchedEffect(retry){
            source=null;failed=false
            if(owner==null){failed=true;return@LaunchedEffect}
            while(isActive && reader.attachmentSessionKey()==owner){
                // Hide the earlier reading lease before a refresh can stall.
                source=null
                val result=withTimeoutOrNull(12_000){reader.readQuotedUpdate(target)}
                if(!isActive)return@LaunchedEffect
                if(reader.attachmentSessionKey()!=owner){source=null;failed=true;return@LaunchedEffect}
                val confirmed=result?.getOrNull()
                if(confirmed==null){failed=true;return@LaunchedEffect}
                source=confirmed
                delay(45_000)
            }
            source=null;failed=true
        }
        AlertDialog(onDismissRequest=onClose,title={Text("Original update",Modifier.semantics{heading()})},text={
            Column(Modifier.fillMaxWidth().verticalScroll(rememberScrollState()),verticalArrangement=Arrangement.spacedBy(12.dp)){
                val current=source
                if(current!=null){
                    val colors=MaterialTheme.colorScheme
                    Column(verticalArrangement=Arrangement.spacedBy(3.dp)){
                        Text(current.author.name,fontWeight=FontWeight.SemiBold,style=MaterialTheme.typography.titleMedium)
                        Text(if(current.audience=="public")"Public" else "Connections",
                            style=MaterialTheme.typography.labelSmall,color=colors.onSurfaceVariant)
                    }
                    if(current.body.isNotEmpty())Text(current.body,style=MaterialTheme.typography.bodyLarge)
                    if(current.media.isNotEmpty())ReaderMedia(reader,current.media)
                }else{
                    Surface(Modifier.fillMaxWidth(),shape=RoundedCornerShape(14.dp),color=MaterialTheme.colorScheme.surfaceContainerLow){
                        Column(Modifier.fillMaxWidth().padding(12.dp),verticalArrangement=Arrangement.spacedBy(8.dp)){
                            if(failed){
                                Text("The original could not be confirmed. No saved copy is shown.",
                                    Modifier.semantics{liveRegion=LiveRegionMode.Polite},style=MaterialTheme.typography.bodyMedium)
                                TextButton(onClick={retry++}){Text("Check again")}
                            }else{
                                Text("Checking access to the original",style=MaterialTheme.typography.bodyMedium)
                                LinearProgressIndicator(Modifier.fillMaxWidth())
                            }
                        }
                    }
                }
            }
        },confirmButton={TextButton(onClick=onClose){Text(if(target.saved)"Back to Saved" else "Back to feed")}})
    }
}
