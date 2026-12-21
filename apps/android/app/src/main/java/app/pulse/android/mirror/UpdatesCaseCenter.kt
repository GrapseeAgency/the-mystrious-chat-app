package app.pulse.android.mirror

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import app.pulse.domain.model.PulseApiException
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.*
import java.time.Instant
import java.time.ZoneId
import java.time.format.DateTimeFormatter
import java.time.format.FormatStyle
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch

private fun caseDate(value:String)=runCatching{
    DateTimeFormatter.ofLocalizedDateTime(FormatStyle.MEDIUM,FormatStyle.SHORT).withZone(ZoneId.systemDefault()).format(Instant.parse(value))
}.getOrElse{"Date unavailable"}
private fun caseState(value:String)=when(value){
    "eligible"->"Eligible to appeal";"pending"->"Appeal received";"accepted"->"Appeal accepted"
    "denied"->"Appeal not granted";else->"Case closed"
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
internal fun UpdatesCaseCenter(reader:PulseRepository,onClose:()->Unit){
    var filter by remember(reader){mutableStateOf(UpdateCaseScope.Active)}
    var trail by remember(reader){mutableStateOf(listOf(""))}
    var target by remember(reader){mutableStateOf<UpdateCaseTarget?>(null)}
    var refresh by remember(reader){mutableIntStateOf(0)}
    val chosen=target
    if(chosen!=null){key(reader,chosen){UpdateCaseDetail(reader,chosen){target=null}};return}
    val cursor=trail.last()
    key(reader,filter,cursor,refresh){
        var page by remember{mutableStateOf<UpdateAuthorCases?>(null)}
        var busy by remember{mutableStateOf(true)};var problem by remember{mutableStateOf<String?>(null)}
        LaunchedEffect(Unit){
            val result=reader.readUpdateCases(UpdateCaseRequest(filter,cursor))
            if(!isActive || reader.attachmentSessionKey()==null)return@LaunchedEffect
            busy=false;result.onSuccess{page=it}.onFailure{
                problem=when((it as? PulseApiException)?.status){
                    404->"Author appeals aren’t available on this server."
                    409->"This page expired. Open the first page."
                    else->"Cases could not be checked. No saved copy is shown."
                }
            }
            if(page!=null){delay(60_000);page=null;problem="This page expired. Refresh its current cases."}
        }
        AlertDialog(onDismissRequest=onClose,title={Text("My moderation cases")},text={
            Column(Modifier.fillMaxWidth().verticalScroll(rememberScrollState()),verticalArrangement=Arrangement.spacedBy(7.dp)){
                Text("Only the status of your updates is shown, not reports or staff details.",style=MaterialTheme.typography.bodySmall)
                FlowRow(
                    horizontalArrangement = Arrangement.spacedBy(6.dp),
                    verticalArrangement = Arrangement.spacedBy(4.dp),
                ) {
                    UpdateCaseScope.entries.forEach { v ->
                        FilterChip(selected=filter==v,onClick={if(filter!=v){filter=v;trail=listOf("")}},label={Text(v.label)})
                    }
                }
                if(busy)LinearProgressIndicator(Modifier.fillMaxWidth())
                problem?.let{Text(it)}
                page?.let{p->
                    if(p.items.isEmpty())Text(if(filter==UpdateCaseScope.Active)"No active holds on this page." else "No submitted appeals on this page.")
                    p.items.forEach{item->TextButton(onClick={target=item.target}){
                        Column(Modifier.fillMaxWidth()){
                            Text(caseState(item.status)+" · "+caseDate(item.heldAt))
                            Text("Update ending "+item.postId.takeLast(8),style=MaterialTheme.typography.bodySmall)
                        }
                    }}
                    p.next?.let{next->TextButton(onClick={trail=(trail+next).takeLast(32)}){Text("Older")}}
                }
                if(trail.size>1)TextButton(onClick={trail=trail.dropLast(1)}){Text("Previous")}
                if(cursor.isNotEmpty())TextButton(onClick={trail=listOf("")}){Text("First page")}
            }
        },dismissButton={TextButton(onClick=onClose){Text("Close")}},confirmButton={
            TextButton(enabled=!busy,onClick={refresh++}){Text("Refresh")}
        })
    }
}

@Composable
private fun UpdateCaseDetail(reader:PulseRepository,target:UpdateCaseTarget,back:()->Unit){
    val scope=rememberCoroutineScope()
    var proof by remember{mutableStateOf<UpdateAuthorCase?>(null)}
    var statement by remember{mutableStateOf("")}
    var problem by remember{mutableStateOf<String?>(null)}
    var busy by remember{mutableStateOf(true)};var refresh by remember{mutableIntStateOf(0)}
    var discard by remember{mutableStateOf(false)}
    fun leave(){if(!busy){if(statement.isNotEmpty())discard=true else back()}}
    LaunchedEffect(refresh){
        proof=null;problem=null;busy=true
        val result=reader.readUpdateCase(target)
        if(!isActive || reader.attachmentSessionKey()==null)return@LaunchedEffect
        busy=false;result.onSuccess{proof=it;if(it.status!="eligible")statement=""}.onFailure{
            problem=if((it as? PulseApiException)?.status==404)"This case is no longer available." else "Could not confirm the current case."
        }
    }
    LaunchedEffect(proof,busy){
        if(proof!=null && !busy){delay(60_000);proof=null;problem="The case review expired. Check its current status before sending."}
    }
    if(discard){
        AlertDialog(onDismissRequest={discard=false},title={Text("Discard unsent appeal?")},text={Text("This text is not saved on the server.")},
            dismissButton={TextButton(onClick={discard=false}){Text("Keep editing")}},
            confirmButton={TextButton(onClick=back){Text("Discard and return")}})
        return
    }
    val note=statement.trim();val length=note.codePointCount(0,note.length)
    AlertDialog(onDismissRequest={leave()},title={Text("My update case")},text={
        Column(Modifier.fillMaxWidth().verticalScroll(rememberScrollState()),verticalArrangement=Arrangement.spacedBy(8.dp)){
            if(busy)LinearProgressIndicator(Modifier.fillMaxWidth())
            proof?.let{p->
                Text(caseState(p.status));Text("Update ending "+p.postId.takeLast(8))
                Text("Held: "+caseDate(p.heldAt),style=MaterialTheme.typography.bodySmall)
                p.submittedAt?.let{Text("Submitted: "+caseDate(it),style=MaterialTheme.typography.bodySmall)}
                p.resolvedAt?.let{Text("Resolved: "+caseDate(it),style=MaterialTheme.typography.bodySmall)}
                if(p.status=="eligible"){
                    OutlinedTextField(value=statement,onValueChange={statement=it},label={Text("Why should this hold be reviewed?")},
                        supportingText={Text("$length / 1,000")},maxLines=6,isError=length>1000,enabled=!busy)
                    Text("Only send text you intend the review team to read. Leaving the app clears unsent text.",style=MaterialTheme.typography.bodySmall)
                }else if(p.status=="accepted"){Text("Removing this hold does not change your audience or other access rules.",style=MaterialTheme.typography.bodySmall)}
            }
            problem?.let{Text(it)}
            TextButton(enabled=!busy,onClick={refresh++}){Text("Check case")}
        }
    },dismissButton={TextButton(enabled=!busy,onClick={leave()}){Text("Back to cases")}},confirmButton={
        if(proof?.status=="eligible")TextButton(enabled=!busy && length in 1..1000 && '\u0000' !in note,onClick={
            if(reader.attachmentSessionKey()!=null){
                busy=true;scope.launch{
                    val sent=reader.submitUpdateAppeal(target,note)
                    if(!isActive || reader.attachmentSessionKey()==null)return@launch
                    busy=false;sent.onSuccess{proof=it;statement="";problem=null}.onFailure{
                        proof=null;problem=when((it as? PulseApiException)?.status){
                            404->"This case is no longer available."
                            409->"The hold changed or an appeal already exists. Check the current case."
                            else->"Submission wasn’t confirmed. Check this case before trying again."
                        }
                    }
                }
            }
        }){Text("Submit appeal")}
    })
}
