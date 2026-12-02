package app.pulse.feature.stories

import android.graphics.Paint
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.Alignment
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.drawIntoCanvas
import androidx.compose.ui.graphics.nativeCanvas
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.unit.dp
import app.pulse.protocol.StarlinkGraph
import kotlinx.coroutines.delay
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.currentCoroutineContext
import kotlin.math.cos
import kotlin.math.sin

@OptIn(ExperimentalMaterial3Api::class)
@Composable
internal fun StarlinkSheet(storyId:String,authorId:String,session:StoriesViewModel.ComposerSession,storiesVm:StoriesViewModel,available:Set<String>,onClose:()->Unit,onOpen:(String)->Unit){
    var graph by remember(storyId,session){mutableStateOf<StarlinkGraph?>(null)}
    var error by remember(storyId,session){mutableStateOf<String?>(null)}
    var actionError by remember(storyId,session){mutableStateOf<String?>(null)}
    var busy by remember(storyId,session){mutableStateOf(false)}
    var retry by remember(storyId,session){mutableStateOf(0)}
    val scope=rememberCoroutineScope()
    fun current()=storiesVm.acceptsComposer(session)
    suspend fun refresh(){
        if(!current())return
        val response=session.account.starlinkGraph(storyId)
        currentCoroutineContext().ensureActive()
        if(!current())return
        response.fold(onSuccess={g->
            graph=g?.takeIf{it.authorId==authorId}
            error=if(graph==null)"Starlink is unavailable for this story." else null
        },onFailure={graph=null;error=it.message?:"Could not load Starlink."})
    }
    LaunchedEffect(storyId,session,busy,retry){
        if(busy)return@LaunchedEffect
        while(current()){refresh();delay(15000)}
    }
    fun change(target:String,linked:Boolean,expected:Boolean){
        if(busy||!current())return
        busy=true;actionError=null
        scope.launch{
            try{
                val result=session.account.starlinkChange(storyId,target,linked,expected)
                currentCoroutineContext().ensureActive()
                if(!current())return@launch
                result.fold(onSuccess={next->
                    if(next.authorId==authorId){graph=next;error=null}
                    else{graph=null;error="Story changed."}
                },onFailure={actionError=it.message?:"Link not confirmed. Refresh and retry."})
            }finally{busy=false}
        }
    }
    ModalBottomSheet(onDismissRequest=onClose){
        Column(Modifier.fillMaxWidth().verticalScroll(rememberScrollState()).padding(20.dp),verticalArrangement=Arrangement.spacedBy(12.dp)){
            Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically){
                Text("Starlink",style=MaterialTheme.typography.headlineSmall,modifier=Modifier.weight(1f))
                TextButton(onClick=onClose){Text("Close")}
            }
            val g=graph
            if(error!=null){Text(error.orEmpty());TextButton(onClick={retry++}){Text("Retry")}}
            else if(g==null)CircularProgressIndicator()
            else{
                Text(if(g.canEdit)"Connect your active stories into a constellation. Up to three links per story." else "The author’s active story constellation.")
                StarlinkCanvas(g)
                if(g.hasMore)Text("Showing the selected story and up to 23 recent stories.",style=MaterialTheme.typography.bodySmall)
                if(g.nodes.size==1)Text("Post another story to begin a constellation.")
                g.nodes.forEachIndexed{index,node->
                    val active=node.id==storyId
                    val linked=g.linked(storyId,node.id)
                    Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(4.dp)){
                        Column(Modifier.weight(1f)){
                            Text("${index+1}. ${node.label}",maxLines=2,style=MaterialTheme.typography.bodyMedium)
                            Text(if(active)"Current story" else if(linked)"Linked" else "Unlinked",style=MaterialTheme.typography.bodySmall)
                        }
                        if(!active && node.id in available)TextButton(onClick={if(current())onOpen(node.id)},enabled=!busy){Text("Open")}
                        if(!active && g.canEdit)TextButton(onClick={change(node.id,!linked,linked)},enabled=!busy){Text(if(linked)"Unlink" else "Link")}
                    }
                    HorizontalDivider()
                }
                if(busy)LinearProgressIndicator(Modifier.fillMaxWidth())
                actionError?.let{Text(it,color=MaterialTheme.colorScheme.error)}
            }
            Spacer(Modifier.height(12.dp))
        }
    }
}

@Composable
private fun StarlinkCanvas(g:StarlinkGraph){
    Canvas(Modifier.fillMaxWidth().height(230.dp)){
        drawRect(Color(0xFF111D2C))
        val n=g.nodes.size
        val center=Offset(size.width/2,size.height/2)
        val radius=minOf(size.width,size.height)*.39f
        val positions=g.nodes.mapIndexed{index,node->
            val outer=n<=12||index<12
            val count=if(n<=12)n else if(outer)12 else n-12
            val i=if(outer)index else index-12
            val angle=2.0*Math.PI*i/count-Math.PI/2
            val r=if(outer)radius else radius*.5f
            node.id to Offset(center.x+cos(angle).toFloat()*r,center.y+sin(angle).toFloat()*r)
        }.toMap()
        g.edges.forEach{edge->
            val a=positions[edge.lowId];val b=positions[edge.highId]
            if(a!=null&&b!=null)drawLine(Color(0xFFCAA66D),a,b,strokeWidth=1.5.dp.toPx())
        }
        g.nodes.forEachIndexed{index,node->
            val p=positions.getValue(node.id)
            val r=if(node.id==g.storyId)13.dp.toPx() else 10.dp.toPx()
            drawCircle(Color(0x44F4DDA8),r*1.35f,p)
            drawCircle(if(node.id==g.storyId)Color(0xFFF4DDA8) else Color(0xFF7897B7),r,p)
            drawIntoCanvas{canvas->
                val paint=Paint(Paint.ANTI_ALIAS_FLAG).apply{color=android.graphics.Color.rgb(17,29,44);textSize=10.dp.toPx();textAlign=Paint.Align.CENTER;isFakeBoldText=true}
                canvas.nativeCanvas.drawText((index+1).toString(),p.x,p.y-(paint.ascent()+paint.descent())/2,paint)
            }
        }
    }
}
