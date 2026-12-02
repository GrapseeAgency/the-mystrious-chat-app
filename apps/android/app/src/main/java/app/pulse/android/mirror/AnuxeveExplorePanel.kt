package app.pulse.android.mirror

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.clickable
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.AnuxeveDiscoveryPreference
import app.pulse.protocol.AnuxeveDiscoveryPage
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.delay

@Composable
internal fun AnuxeveExplorePanel(repository:PulseRepository,owner:String,onProfile:(String)->Unit){
    val epoch=repository.attachmentSessionKey()
    val bound=remember(repository,owner,epoch){repository.boundToCurrentAccount()}
    var confirmed by remember(bound,epoch){mutableStateOf<AnuxeveDiscoveryPreference?>(null)}
    var draft by remember(bound,epoch){mutableStateOf<AnuxeveDiscoveryPreference?>(null)}
    var opened by remember(bound,epoch){mutableStateOf(false)}
    var error by remember(bound,epoch){mutableStateOf<String?>(null)}
    var busy by remember(bound,epoch){mutableStateOf(false)}
    var retry by remember(bound,epoch){mutableStateOf(0)}
    var input by remember(bound,epoch){mutableStateOf("")}
    var query by remember(bound,epoch){mutableStateOf("")}
    var after by remember(bound,epoch){mutableStateOf("")}
    var page by remember(bound,epoch){mutableStateOf<AnuxeveDiscoveryPage?>(null)}
    var pageError by remember(bound,epoch){mutableStateOf<String?>(null)}
    val scope=rememberCoroutineScope()
    fun current()=epoch!=null && repository.attachmentSessionKey()==epoch && bound.viewerId==owner
    suspend fun load(){
        if(!current())return
        val result=bound.anuxeveDiscoverySettings()
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if(!current())return
        result.fold(onSuccess={confirmed=it?.preference;error=null},onFailure={confirmed=null;page=null;error=it.message?:"Discovery unavailable"})
    }
    LaunchedEffect(bound,epoch,retry){load()}
    val saved=confirmed
    LaunchedEffect(bound,epoch,opened,saved?.revision,query,after,retry){
        page=null;pageError=null
        if(!opened||saved==null||saved.visibility=="off")return@LaunchedEffect
        while(current()){
            val result=bound.anuxeveDiscover(saved.visibility,query,after)
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            if(!current())return@LaunchedEffect
            result.fold(onSuccess={page=it;pageError=null},onFailure={page=null;pageError=it.message?:"Discovery unavailable"})
            delay(15000)
        }
    }
    if(saved==null && error==null)return
    Column(Modifier.fillMaxWidth().padding(12.dp),verticalArrangement=Arrangement.spacedBy(8.dp)){
        TextButton(onClick={opened=!opened}){Text(if(opened)"Close Explore" else "Explore · discover people")}
        if(opened){
            if(error!=null){Text(error.orEmpty());TextButton(onClick={retry++}){Text("Retry")};return@Column}
            val pref=draft?:saved?:return@Column
            Text("Choose who can discover you. No GPS or precise location is collected.",style=MaterialTheme.typography.bodySmall)
            Row(horizontalArrangement=Arrangement.spacedBy(4.dp)){
                listOf("off" to "Hidden","region" to "Region","global" to "Worldwide").forEach{(mode,label)->
                    FilterChip(selected=pref.visibility==mode,onClick={draft=pref.copy(visibility=mode,region=if(mode=="region")pref.region?:"" else null)},label={Text(label)},enabled=!busy)
                }
            }
            if(pref.visibility=="region")OutlinedTextField(value=pref.region.orEmpty(),onValueChange={draft=pref.copy(region=it.take(64))},label={Text("Province or state")},singleLine=true,enabled=!busy,modifier=Modifier.fillMaxWidth())
            if(draft!=null){
                Row{
                    Button(enabled=!busy,onClick={
                        if(!current())return@Button
                        busy=true;error=null
                        scope.launch{
                            try{
                                val result=bound.anuxeveDiscoverySave(pref)
                                if(!current())return@launch
                                result.fold(onSuccess={confirmed=it.preference;draft=null;page=null;after="";query="";input=""},onFailure={error=it.message?:"Settings not confirmed";load()})
                            }finally{busy=false}
                        }
                    }){Text("Save privacy")}
                    TextButton(enabled=!busy,onClick={draft=null}){Text("Discard")}
                }
            }
            if(saved?.visibility=="off")Text("You are hidden from Explore.")
            else if(saved!=null){
                OutlinedTextField(input,{input=it.take(32)},label={Text("Name or username")},singleLine=true,modifier=Modifier.fillMaxWidth())
                TextButton(onClick={after="";query=input.trim();retry++}){Text("Search")}
                if(pageError!=null){Text(pageError.orEmpty());TextButton(onClick={retry++}){Text("Retry")}}
                else if(page==null)Text("Finding people…")
                else if(page?.people?.isEmpty()==true)Text("No matching people yet.")
                else page?.people?.forEach{p->
                    TextButton(onClick={if(current())onProfile(p.id)},modifier=Modifier.fillMaxWidth()){Text(p.name+(p.username?.let{" · @$it"}?:""))}
                }
                Row{
                    if(after.isNotEmpty())TextButton(onClick={after=""}){Text("First page")}
                    page?.nextCursor?.let{cursor->TextButton(onClick={after=cursor}){Text("Next page")}}
                }
            }
        }
    }
}
