package app.pulse.android.mirror

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.UpdateTopic
import java.util.Locale

private val postTag=Regex("[a-z]{2,3}(-[a-z0-9]{2,8}){0,3}")

/** This changes only unsent author metadata. Never initialize it from location, UI locale or viewer interests. */
@Composable
internal fun UpdatesPostLabels(reader:PulseRepository,initialLanguage:String?,initialTopics:List<String>,
                               cancel:()->Unit,apply:(String?,List<String>)->Unit){
    var tag by remember{mutableStateOf(initialLanguage?.takeIf{it.isNotBlank()})}
    var selected by remember{mutableStateOf(initialTopics.distinct())}
    var query by remember{mutableStateOf("")}
    var catalog by remember{mutableStateOf<List<UpdateTopic>?>(null)}
    var unavailable by remember{mutableStateOf(false)}
    var retry by remember{mutableIntStateOf(0)}
    LaunchedEffect(reader,retry){
        catalog=null;unavailable=false
        val result=reader.readUpdatePostTopics()
        if(reader.attachmentSessionKey()!=null){catalog=result.getOrNull();unavailable=result.isFailure}
    }
    val display=Locale.getDefault()
    val languages=remember(display){Locale.getISOLanguages().filter{postTag.matches(it)}.map{it to Locale.forLanguageTag(it).getDisplayLanguage(display)}}
    val suggestions=remember(query,languages){
        val q=query.trim().lowercase(Locale.ROOT)
        if(q.isEmpty())emptyList() else buildList<String>{
            if(postTag.matches(q) && languages.any{it.first==q.substringBefore('-')})add(q)
            languages.filter{it.first.startsWith(q) || it.second.contains(q,ignoreCase=true)}.forEach{if(size<6 && it.first !in this)add(it.first)}
        }
    }
    val known=catalog?.associateBy{it.id}
    val eligible=selected.size<=5 && selected.all{if(known==null)it in initialTopics else it in known}
    AlertDialog(onDismissRequest=cancel,title={Text("Post labels")},text={
        Column(Modifier.fillMaxWidth().verticalScroll(rememberScrollState()),verticalArrangement=Arrangement.spacedBy(5.dp)){
            Text("Optional. Label what you wrote, not what you want to read.",style=MaterialTheme.typography.bodySmall)
            Text("Language",style=MaterialTheme.typography.titleSmall)
            val chosen=tag
            if(chosen!=null)TextButton(onClick={tag=null}){Text("Remove "+Locale.forLanguageTag(chosen).getDisplayName(display)+" ("+chosen+")")}
            else Text("Not specified",style=MaterialTheme.typography.bodySmall)
            OutlinedTextField(query,{query=it.take(80)},singleLine=true,label={Text("Find a language by name or tag")})
            suggestions.forEach{code->TextButton(onClick={tag=code;query=""}){Text(Locale.forLanguageTag(code).getDisplayName(display)+" ("+code+")")}}
            Text("Topics · "+selected.size+"/5",style=MaterialTheme.typography.titleSmall)
            selected.forEach{id->
                val label=known?.get(id)?.label ?: id
                TextButton(onClick={selected=selected-id}){Text("Remove "+label+(if(known!=null && id !in known)" (no longer available)" else ""))}
            }
            if(known==null){
                if(unavailable){Text("Available topics couldn’t be loaded.");TextButton(onClick={retry++}){Text("Retry topics")}}
                else LinearProgressIndicator(Modifier.fillMaxWidth())
            }else if(selected.size<5){
                catalog.orEmpty().filterNot{it.id in selected}.forEach{topic->
                    TextButton(onClick={selected=(selected+topic.id).distinct().take(5)}){Text("Add "+topic.label)}
                }
            }
        }
    },dismissButton={TextButton(onClick=cancel){Text("Cancel")}},
        confirmButton={TextButton(enabled=eligible,onClick={if(reader.attachmentSessionKey()!=null)apply(tag,selected)}){Text("Use on this post")}})
}
