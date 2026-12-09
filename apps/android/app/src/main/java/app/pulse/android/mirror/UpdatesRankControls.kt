package app.pulse.android.mirror

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.unit.dp
import app.pulse.domain.model.PulseApiException
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.UpdateRankControls
import java.util.Locale
import kotlinx.coroutines.launch

private val tagPattern=Regex("[a-z]{2,3}(-[a-z0-9]{2,8}){0,3}")
private enum class Review { Reset, Enable, Discard, Reload }

@Composable
private fun ConsentSwitch(title:String,detail:String,checked:Boolean,enabled:Boolean,onChange:(Boolean)->Unit){
    Column(Modifier.fillMaxWidth().toggleable(checked,enabled,Role.Switch,onChange).padding(vertical=6.dp)){
        Row(verticalAlignment=Alignment.CenterVertically){Text(title,Modifier.weight(1f));Switch(checked=checked,onCheckedChange=null,enabled=enabled)}
        Text(detail,style=MaterialTheme.typography.bodySmall)
    }
}

@Composable
internal fun UpdatesRankControlsDialog(reader:PulseRepository,onClose:()->Unit,onChanged:()->Unit){
    val scope=rememberCoroutineScope()
    var baseline by remember{mutableStateOf<UpdateRankControls?>(null)};var wanted by remember{mutableStateOf<UpdateRankControls?>(null)}
    var busy by remember{mutableStateOf(false)};var stale by remember{mutableStateOf(false)}
    var message by remember{mutableStateOf<String?>(null)};var confirm by remember{mutableStateOf<Review?>(null)}
    var query by remember{mutableStateOf("")}
    val dirty=wanted!=baseline
    val display=Locale.getDefault()
    val names=remember(display){Locale.getISOLanguages().filter{tagPattern.matches(it)}.map{it to Locale.forLanguageTag(it).getDisplayLanguage(display)}}
    fun reload(){
        if(busy || reader.attachmentSessionKey()==null)return
        busy=true;scope.launch{
            val result=reader.readUpdateRankControls()
            if(reader.attachmentSessionKey()==null)return@launch
            result.onSuccess{baseline=it;wanted=it;stale=false;message=null;query=""}
                .onFailure{message="Couldn’t load current settings. No changes were applied."};busy=false
        }
    }
    fun save(reset:Boolean){
        val original=baseline?:return;val desired=wanted?:return
        if(busy || stale || (reset && dirty) || reader.attachmentSessionKey()==null)return
        busy=true;scope.launch{
            val result=reader.writeUpdateRankControls(original,desired,reset)
            if(reader.attachmentSessionKey()==null)return@launch
            busy=false
            result.onSuccess{baseline=it;wanted=it;onChanged()}.onFailure{
                stale=(it as? PulseApiException)?.status==409
                message=if(stale)"These settings changed elsewhere. Review the current values before applying your choices." else "The server didn’t confirm the change. Your selections remain here."
            }
        }
    }
    LaunchedEffect(reader){reload()}
    val dialog=confirm
    if(dialog!=null){
        AlertDialog(onDismissRequest={confirm=null},title={Text(when(dialog){Review.Reset->"Reset feed learning?";Review.Enable->"Enable optional data use?";Review.Discard->"Discard these changes?";Review.Reload->"Replace unsaved selections?"})},
            text={Text(when(dialog){
                Review.Reset->"Updates will stop using earlier activity for recommendations and remove recorded feed impressions. Your saved posts, Nods and chosen interests stay."
                Review.Enable->listOfNotNull("Record which posts appeared in your For You feed.".takeIf{wanted?.recordFeedImpressions==true && baseline?.recordFeedImpressions==false},
                    "Use your public follows to help discover creators.".takeIf{wanted?.sharePublicFollowsForDiscovery==true && baseline?.sharePublicFollowsForDiscovery==false}).joinToString(" ")
                Review.Discard->"These unsaved selections will not be applied."
                Review.Reload->"Local selections are replaced only if the current settings load."
            })},dismissButton={TextButton(onClick={confirm=null}){Text("Keep editing")}},
            confirmButton={TextButton(onClick={confirm=null;when(dialog){Review.Reset->save(true);Review.Enable->save(false);Review.Discard->onClose();Review.Reload->reload()}}){Text(when(dialog){Review.Reset->"Reset learning";Review.Enable->"Save choices";Review.Discard->"Discard";Review.Reload->"Load current"})}})
        return
    }
    AlertDialog(onDismissRequest={if(!busy){if(dirty)confirm=Review.Discard else onClose()}},title={Text("Ranking and privacy")},text={
        Column(Modifier.verticalScroll(rememberScrollState())){
            if(busy)LinearProgressIndicator();message?.let{Text(it)}
            wanted?.let{v->
                Text("Preferred feed languages",style=MaterialTheme.typography.titleSmall)
                Text("Choose up to eight. This guides ranking; it does not translate posts.",style=MaterialTheme.typography.bodySmall)
                v.languages.forEach{tag->TextButton(enabled=!busy && !stale,onClick={wanted=v.copy(languages=v.languages-tag)}){
                    Text("Remove "+Locale.forLanguageTag(tag).getDisplayName(display)+" ("+tag+")")}}
                OutlinedTextField(query,{query=it.take(80)},label={Text("Find a language by name or tag")},singleLine=true,enabled=!busy && !stale && v.languages.size<8)
                val raw=query.trim().lowercase(Locale.ROOT)
                if(raw.isNotEmpty() && v.languages.size<8){
                    val tags=((if(tagPattern.matches(raw))listOf(raw)else emptyList())+names.filter{(code,label)->code.startsWith(raw) || label.contains(raw,ignoreCase=true)}.map{it.first})
                        .distinct().filter{it !in v.languages}.take(6)
                    tags.forEach{tag->TextButton(enabled=!busy && !stale,onClick={wanted=v.copy(languages=(v.languages+tag).sorted());query=""}){
                        Text("Add "+Locale.forLanguageTag(tag).getDisplayName(display)+" ("+tag+")")}}
                }
                ConsentSwitch("Learn from my activity","Use my activity to personalize For You. Explicit interests still apply when this is off.",v.learnFromActivity,!busy && !stale){
                    wanted=v.copy(learnFromActivity=it,recordFeedImpressions=it && v.recordFeedImpressions)}
                ConsentSwitch("Record feed impressions","Allow measurement of which posts appeared in my ranked feed. Requires activity learning.",v.recordFeedImpressions,!busy && !stale && v.learnFromActivity){
                    wanted=v.copy(recordFeedImpressions=it)}
                ConsentSwitch("Contribute public follows","Allow public follows to contribute to creator discovery. Only available on public accounts.",v.sharePublicFollowsForDiscovery,!busy && !stale && v.canSharePublicFollows){
                    wanted=v.copy(sharePublicFollowsForDiscovery=it)}
                TextButton(enabled=!busy && !dirty && !stale,onClick={confirm=Review.Reset}){Text("Reset earlier feed learning")}
            }
            if(stale || baseline==null)TextButton(enabled=!busy,onClick={if(dirty)confirm=Review.Reload else reload()}){Text("Load current settings")}
        }
    },dismissButton={TextButton(enabled=!busy,onClick={if(dirty)confirm=Review.Discard else onClose()}){Text("Close")}},
    confirmButton={TextButton(enabled=!busy && !stale && dirty,onClick={
        if((wanted?.recordFeedImpressions==true && baseline?.recordFeedImpressions==false) || (wanted?.sharePublicFollowsForDiscovery==true && baseline?.sharePublicFollowsForDiscovery==false))confirm=Review.Enable else save(false)
    }){Text("Save choices")}})
}
