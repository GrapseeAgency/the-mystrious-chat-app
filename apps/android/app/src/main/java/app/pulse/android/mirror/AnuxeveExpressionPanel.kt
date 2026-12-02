package app.pulse.android.mirror

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.Alignment
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.AnuxeveProfileExpression
import app.pulse.protocol.AnuxeveExpressionReceipt
import kotlinx.coroutines.delay
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.launch

private fun auraColor(aura:String)=when(aura){
    "amber"->Color(0xFFD6AD66);"jade"->Color(0xFF72B5A1);"moon"->Color(0xFFA8B9EC);"rose"->Color(0xFFD8A2B3);"pulse"->Color(0xFF9772E8);"diamond"->Color(0xFF85DCEC);else->Color(0xFF87909B)
}
private fun human(value:String)=value.replaceFirstChar{it.uppercase()}

@Composable
internal fun AnuxeveExpressionPanel(repository:PulseRepository,viewer:String,subject:String,modifier:Modifier=Modifier){
    val own=viewer==subject
    val epoch=repository.attachmentSessionKey()
    val bound=remember(repository,viewer,epoch){repository.boundToCurrentAccount()}
    var receipt by remember(bound,subject,epoch){mutableStateOf<AnuxeveExpressionReceipt?>(null)}
    var draft by remember(bound,subject,epoch){mutableStateOf<AnuxeveProfileExpression?>(null)}
    var error by remember(bound,subject,epoch){mutableStateOf<String?>(null)}
    var actionError by remember(bound,subject,epoch){mutableStateOf<String?>(null)}
    var busy by remember(bound,subject,epoch){mutableStateOf(false)}
    var retry by remember(bound,subject,epoch){mutableStateOf(0)}
    val scope=rememberCoroutineScope()
    fun current()=epoch!=null && repository.attachmentSessionKey()==epoch && bound.viewerId==viewer
    suspend fun refresh(){
        if(!current())return
        val result=bound.anuxeveExpression(subject)
        currentCoroutineContext().ensureActive()
        if(!current())return
        result.fold(onSuccess={receipt=it;error=null},onFailure={receipt=null;error=it.message?:"Profile expression unavailable."})
    }
    LaunchedEffect(bound,subject,epoch,retry,busy){
        if(busy)return@LaunchedEffect
        while(current()){refresh();delay(15000)}
    }
    val loaded=receipt
    if(!current()||(loaded==null&&(!own||error==null)))return
    val shape=RoundedCornerShape(18.dp)
    Column(modifier.fillMaxWidth().padding(vertical=8.dp).border(1.dp,MirrorArt.Text.copy(alpha=.12f),shape).padding(12.dp),verticalArrangement=Arrangement.spacedBy(10.dp)){
        if(loaded==null){
            Text(error.orEmpty(),color=MirrorArt.TextSoft)
            TextButton(onClick={retry++}){Text("Retry")}
        }else{
            val style=draft?:loaded.style
            Row(verticalAlignment=Alignment.CenterVertically){
                Text("Profile expression",color=MirrorArt.Text,fontWeight=FontWeight.Bold,modifier=Modifier.weight(1f))
                if(own)TextButton(enabled=!busy,onClick={draft=if(draft==null)loaded.style else null;actionError=null}){Text(if(draft==null)"Customize" else "Cancel")}
            }
            ExpressionArt(style,loaded.bio)
            if(own&&draft!=null){
                ExpressionChoices("Mood",loaded.options?.moods?:listOf("none","calm","joyful","reflective","focused","dreamy"),style.mood,!busy){draft=style.copy(mood=it)}
                ExpressionChoices("Aura",loaded.options?.auras?:listOf("none","amber","jade","moon","rose"),style.aura,!busy){draft=style.copy(aura=it)}
                ExpressionChoices("Bio typography",loaded.options?.bios?:listOf("plain","serif","mono"),style.bioStyle,!busy){draft=style.copy(bioStyle=it)}
                ExpressionChoices("Visibility",listOf("private","connections"),style.visibility,!busy){draft=style.copy(visibility=it)}
                Text("Private by default. Connections can see your expression only if you choose Connections. Your existing bio has its own visibility rules.",color=MirrorArt.TextSoft,fontSize=12.sp)
                Button(enabled=!busy,onClick={
                    if(!current())return@Button
                    val requested=draft?:return@Button
                    busy=true;actionError=null
                    scope.launch{
                        try{
                            val result=bound.anuxeveExpressionSave(requested)
                            currentCoroutineContext().ensureActive()
                            if(!current())return@launch
                            result.fold(onSuccess={receipt=it;draft=null},onFailure={actionError=it.message?:"Expression not confirmed. Cancel and refresh before retrying."})
                        }finally{busy=false}
                    }
                },modifier=Modifier.fillMaxWidth()){Text(if(busy)"Saving…" else "Save expression")}
            }
            actionError?.let{Text(it,color=MaterialTheme.colorScheme.error,fontSize=12.sp)}
        }
    }
}
@Composable
private fun ExpressionChoices(label:String,choices:List<String>,selected:String,enabled:Boolean,onSelect:(String)->Unit){
    Text(label,color=MirrorArt.TextSoft,fontSize=12.sp)
    Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(6.dp)){
        choices.forEach{option->FilterChip(selected=selected==option,onClick={onSelect(option)},enabled=enabled,label={Text(human(option))})}
    }
}
@Composable
private fun ExpressionArt(style:AnuxeveProfileExpression,bio:String){
    val tint=auraColor(style.aura)
    Column(Modifier.fillMaxWidth().background(Brush.radialGradient(listOf(tint.copy(alpha=.15f),Color.Transparent)),RoundedCornerShape(14.dp)).padding(12.dp),horizontalAlignment=Alignment.CenterHorizontally){
        Canvas(Modifier.fillMaxWidth().height(96.dp)){
            val scale=minOf(size.width/200f,size.height/96f)
            val c=Offset(size.width/2,size.height/2)
            fun point(x:Float,y:Float)=Offset(c.x+(x-100f)*scale,c.y+(y-48f)*scale)
            for((rx,ry,alpha) in listOf(Triple(62f,34f,.2f),Triple(48f,30f,.45f))){
                drawOval(tint.copy(alpha=alpha),topLeft=Offset(c.x-rx*scale,c.y-ry*scale),size=Size(rx*2*scale,ry*2*scale),style=Stroke(1.dp.toPx()))
            }
            drawCircle(tint,23*scale,c,style=Stroke(1.6.dp.toPx()))
            val star=Path().apply{
                fun move(x:Float,y:Float){val p=point(x,y);moveTo(p.x,p.y)}
                fun curve(cx:Float,cy:Float,x:Float,y:Float){val a=point(cx,cy);val b=point(x,y);quadraticBezierTo(a.x,a.y,b.x,b.y)}
                move(100f,30f);curve(104f,45f,118f,48f);curve(104f,52f,100f,66f);curve(96f,52f,82f,48f);curve(96f,45f,100f,30f);close()
            }
            drawPath(star,tint)
            listOf(51f to 25f,148f to 69f,159f to 29f,43f to 64f).forEach{(x,y)->drawCircle(tint.copy(alpha=.65f),1.7f*scale,point(x,y))}
        }
        if(style.mood!="none")Text(human(style.mood),color=tint,fontWeight=FontWeight.SemiBold)
        if(bio.isNotBlank())Text(bio,color=if(style.bioStyle=="gradient")tint else MirrorArt.Text,fontFamily=when(style.bioStyle){"serif"->FontFamily.Serif;"mono"->FontFamily.Monospace;else->FontFamily.Default},textAlign=TextAlign.Center,fontSize=14.sp)
    }
}
