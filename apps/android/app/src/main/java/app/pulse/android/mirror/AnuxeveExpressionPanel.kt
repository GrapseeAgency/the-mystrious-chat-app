package app.pulse.android.mirror

import androidx.compose.foundation.Canvas
import androidx.compose.animation.core.*
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.repeatOnLifecycle
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawWithContent
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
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
import kotlinx.coroutines.flow.collect
import kotlinx.coroutines.flow.takeWhile
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.launch

private fun auraColor(aura:String)=when(aura){
    "amber"->Color(0xFFD6AD66);"jade"->Color(0xFF72B5A1);"moon"->Color(0xFFA8B9EC);"rose"->Color(0xFFD8A2B3);"pulse"->Color(0xFF9772E8);"diamond"->Color(0xFF85DCEC);else->Color(0xFF87909B)
}
private fun treatmentCanChangeLegacyGradient(draft:AnuxeveProfileExpression, current:AnuxeveProfileExpression)=
    (draft.bioStyle=="gradient")!=(current.bioStyle=="gradient")

private fun human(value:String)=value.replaceFirstChar{it.uppercase()}

@Composable
internal fun AnuxeveExpressionPanel(
    repository:PulseRepository, viewer:String, subject:String, modifier:Modifier=Modifier,
    onStyle: ((AnuxeveProfileExpression?) -> Unit)? = null,
){
    val own=viewer==subject
    val epoch=repository.attachmentSessionKey()
    val bound=remember(repository,viewer,epoch){repository.boundProfileExpression()} ?: return
    var receipt by remember(bound,subject,epoch){mutableStateOf<AnuxeveExpressionReceipt?>(null)}
    var draft by remember(bound,subject,epoch){mutableStateOf<AnuxeveProfileExpression?>(null)}
    var error by remember(bound,subject,epoch){mutableStateOf<String?>(null)}
    var actionError by remember(bound,subject,epoch){mutableStateOf<String?>(null)}
    var busy by remember(bound,subject,epoch){mutableStateOf(false)}
    var retry by remember(bound,subject,epoch){mutableStateOf(0)}
    var foregroundEpoch by remember(bound,subject,epoch){mutableStateOf(0L)}
    var visitorReceipt by remember(bound,subject,epoch){mutableStateOf(0L)}
    val scope=rememberCoroutineScope()
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    fun current()=epoch!=null && repository.attachmentSessionKey()==epoch && bound.attachmentSessionKey()==epoch && bound.viewerId==viewer
    suspend fun refresh(){
        if(!current()||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return
        val phase=foregroundEpoch
        val result=bound.anuxeveExpression(subject)
        currentCoroutineContext().ensureActive()
        if(!current()||busy||foregroundEpoch!=phase||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return
        result.fold(onSuccess={receipt=it;error=null;if(!own)visitorReceipt++},
            onFailure={receipt=null;error=it.message?:"Profile expression unavailable."})
    }
    val latestStyleCallback by rememberUpdatedState(onStyle)
    LaunchedEffect(bound,subject,epoch,retry,busy,lifecycle){
        if(busy)return@LaunchedEffect
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            bound.connectionRefreshes().takeWhile{current()}.collect{refresh();delay(1500)}
        }
    }
    LaunchedEffect(visitorReceipt, bound, subject, epoch){
        if(own||receipt==null)return@LaunchedEffect
        val version=visitorReceipt
        delay(25_000)
        if(current()&&visitorReceipt==version)receipt=null
    }
    LaunchedEffect(receipt?.style, subject, epoch){
        if(current())latestStyleCallback?.invoke(receipt?.style.takeIf{lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)})
    }
    DisposableEffect(bound, subject, epoch, lifecycle) {
        val observer=LifecycleEventObserver { _, event ->
            if(event==Lifecycle.Event.ON_PAUSE){
                foregroundEpoch++; receipt=null; error=null;actionError=null
                if(current())latestStyleCallback?.invoke(null)
            }
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer); latestStyleCallback?.invoke(null) }
    }
    val loaded=receipt
    if(!current()||(loaded==null&&(!own||error==null)))return
    Column(modifier.fillMaxWidth().padding(vertical=8.dp).profileSeasonalPanel().padding(12.dp),verticalArrangement=Arrangement.spacedBy(10.dp)){
        if(loaded==null){
            Text(error.orEmpty(),color=BotanicalChrome.muted)
            TextButton(onClick={retry++}){Text("Retry", color = BotanicalChrome.accent)}
        }else{
            val original=draft
            val style=original?.let{loaded.allowedDraft(it)}?:loaded.style
            val stale=original!=null&&original.revision!=loaded.style.revision
            val accessChanged=original!=null&&(original.aura!=style.aura||original.bioStyle!=style.bioStyle||
                original.layout!=style.layout||original.nameMotion!=style.nameMotion||original.bioFont!=style.bioFont||
                original.bioGradient!=style.bioGradient||original.bioAnimated!=style.bioAnimated||original.statusMotion!=style.statusMotion)
            Row(verticalAlignment=Alignment.CenterVertically){
                Text("Profile expression",color=MirrorArt.Text,fontWeight=FontWeight.Bold,modifier=Modifier.weight(1f))
                if(own)TextButton(enabled=!busy,onClick={draft=if(draft==null)loaded.style else null;actionError=null}){Text(if(draft==null)"Customize" else "Cancel", color = BotanicalChrome.accent)}
            }
            ExpressionArt(style,loaded.bio)
            if(own&&draft!=null){
                ExpressionChoices("Mood",loaded.options?.moods?:listOf("none","calm","joyful","reflective","focused","dreamy"),style.mood,!busy){draft=style.copy(mood=it)}
                ExpressionChoices("Aura",loaded.options?.auras?:listOf("none","amber","jade","moon","rose"),style.aura,!busy){draft=style.copy(aura=it)}
                val fonts=loaded.options?.confirmedBioFonts.orEmpty()
                if(fonts.isNotEmpty()&&style.bioFont!=null){
                    ExpressionChoices("Bio font",fonts,style.bioFont.orEmpty(),!busy){draft=style.copy(bioFont=it)}
                }
                val bios=loaded.options?.bios?:listOf("plain","serif","mono")
                val treatmentReady=loaded.options?.bioTreatment==true&&style.bioGradient!=null&&style.bioAnimated!=null
                if(style.bioFont==null||style.bioFont=="legacy"){
                    val legacyBios=if(treatmentReady)bios.filterNot{it=="gradient"} else bios
                    val legacyStyle=if(treatmentReady&&style.bioStyle=="gradient")"plain" else style.bioStyle
                    ExpressionChoices("Bio typography",legacyBios,legacyStyle,!busy){option->
                        if(option!=legacyStyle)draft=style.copy(bioStyle=option)
                    }
                }else if(!treatmentReady&&"gradient" in bios){
                    val activeEffect=if(style.bioStyle=="gradient")"gradient" else "solid"
                    ExpressionChoices("Bio effect",listOf("solid","gradient"),activeEffect,!busy){effect->
                        if(effect!=activeEffect)draft=style.copy(bioStyle=if(effect=="gradient")"gradient" else "plain")
                    }
                }
                if(treatmentReady){
                    Row(verticalAlignment=Alignment.CenterVertically){
                        Text("Gradient bio text",modifier=Modifier.weight(1f))
                        Switch(checked=style.bioGradient==true,enabled=!busy,onCheckedChange={draft=style.copy(bioGradient=it)})
                    }
                    if(loaded.options?.bioAnimation==true){
                        Row(verticalAlignment=Alignment.CenterVertically){
                            Text("Animate bio text",modifier=Modifier.weight(1f))
                            Switch(checked=style.bioAnimated==true,enabled=!busy,onCheckedChange={draft=style.copy(bioAnimated=it)})
                        }
                    }
                }
                loaded.options?.layouts?.takeIf { it.isNotEmpty() }?.let { options ->
                    ExpressionChoices("Layout",options,style.layout ?: "classic",!busy){draft=style.copy(layout=it)}
                }
                val statusMotions=loaded.options?.confirmedStatusMotions.orEmpty()
                if(statusMotions.isNotEmpty()){
                    ExpressionChoices("Status animation",statusMotions,style.statusMotion ?: "still",!busy){draft=style.copy(statusMotion=it)}
                    Text("Plays once on your profile when you have a custom status. Sharing follows profile expression visibility.",
                        color=MirrorArt.TextSoft,fontSize=12.sp)
                }
                if(loaded.options?.nameMotion==true){
                    Row(verticalAlignment=Alignment.CenterVertically,
                        horizontalArrangement=Arrangement.spacedBy(8.dp)){
                        Text("Animate profile handle",modifier=Modifier.weight(1f))
                        Switch(checked=style.nameMotion==true,enabled=!busy,
                            onCheckedChange={draft=style.copy(nameMotion=it)})
                    }
                }
                if (loaded.options?.avatarExpression == true) {
                    Row(verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Text("Show the mood you choose on your avatar", modifier = Modifier.weight(1f))
                        Switch(checked = style.avatarExpression == true, enabled = !busy,
                            onCheckedChange = { draft = style.copy(avatarExpression = it) })
                    }
                    Text("Uses only your chosen mood and profile expression visibility. No face analysis or microphone input.",
                        color = MirrorArt.TextSoft, fontSize = 12.sp)
                }
                ExpressionChoices("Visibility",listOf("private","connections"),style.visibility,!busy){draft=style.copy(visibility=it)}
                Text("Private by default. Connections can see your expression only if you choose Connections. Your existing bio has its own visibility rules.",color=MirrorArt.TextSoft,fontSize=12.sp)
                if(stale)Text("Expression changed elsewhere. Cancel and reopen this editor before saving.",color=MirrorArt.TextSoft)
                else if(accessChanged)Text("Access changed. Only options still available will be saved.",color=MirrorArt.TextSoft)
                Button(enabled=!busy&&!stale,onClick={
                    if(!current()||stale||draft==null||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return@Button
                    val phase=foregroundEpoch
                    val legacyGradientChanges = treatmentCanChangeLegacyGradient(style, loaded.style)
                    val requested=style.copy(
                        statusMotion=style.statusMotion.takeUnless{it==loaded.style.statusMotion},
                        bioFont=style.bioFont.takeUnless{it==loaded.style.bioFont},
                        bioGradient=style.bioGradient.takeUnless{it==loaded.style.bioGradient&&!legacyGradientChanges},
                        bioAnimated=style.bioAnimated.takeUnless{it==loaded.style.bioAnimated&&
                            (!legacyGradientChanges||loaded.options?.bioAnimation!=true)},
                    )
                    busy=true;actionError=null
                    scope.launch{
                        try{
                            val result=bound.anuxeveExpressionSave(requested,loaded.saveOperationVersion==1){
                                current()&&foregroundEpoch==phase&&receipt?.style?.revision==requested.revision&&lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
                            }
                            currentCoroutineContext().ensureActive()
                            if(!current()||foregroundEpoch!=phase||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return@launch
                            result.fold(onSuccess={receipt=it;draft=null},onFailure={
                                receipt=null
                                actionError="Save not confirmed. Review the latest expression before saving again."
                            })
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
        choices.forEach{option->FilterChip(selected=selected==option,onClick={onSelect(option)},enabled=enabled,label={Text(human(option))},colors=profileBotanicalChipColors())}
    }
}
@Composable
private fun ExpressionArt(style:AnuxeveProfileExpression,bio:String){
    val tint = auraColor(style.aura)
    Column(Modifier.fillMaxWidth().background(Brush.radialGradient(listOf(tint.copy(alpha = .15f), Color.Transparent)), RoundedCornerShape(14.dp)).padding(12.dp), horizontalAlignment = Alignment.CenterHorizontally) {
        Box(Modifier.fillMaxWidth().height(96.dp), contentAlignment = Alignment.Center) {
            Canvas(Modifier.matchParentSize()) {
                val radius = minOf(size.height * .42f, size.width * .39f)
                if (radius <= 0f) return@Canvas
                for (factor in listOf(1f, .84f)) {
                    val rx = radius * 1.64f * factor
                    val ry = radius * .66f * factor
                    drawOval(tint.copy(alpha = if (factor == 1f) .19f else .34f),
                        topLeft = center - Offset(rx, ry), size = Size(rx * 2, ry * 2), style = Stroke(1.dp.toPx()))
                }
            }
            ProfileAvatarAura(style, Modifier.size(66.dp), preview = true)
        }
        if(style.mood!="none")Text(human(style.mood),color=tint,fontWeight=FontWeight.SemiBold)
        if (bio.isNotBlank()) ProfileBioText(bio, style.bioStyle, MirrorArt.Text, tint, align = TextAlign.Center, typeface = style.bioFont, useGradient = style.bioGradient, animate = style.bioAnimated)
    }
}


@Composable
internal fun ProfileAvatarAura(
    style: AnuxeveProfileExpression?, modifier: Modifier = Modifier, preview: Boolean = false,
) {
    Box(modifier) {
        ProfileAuraRing(style, Modifier.matchParentSize(), preview)
        if (style?.avatarExpression == true && style.mood != "none") {
            MoodAvatarMark(style.mood, style.avatarMotion == true,
                Modifier.align(Alignment.BottomStart).padding(2.dp), label = !preview)
        }
    }
}

@Composable
private fun ProfileAuraRing(style: AnuxeveProfileExpression?, modifier: Modifier, preview: Boolean) {
    val aura = style?.aura?.takeUnless { it == "none" } ?: return
    val tint = auraColor(aura)
    val state by LocalLifecycleOwner.current.lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    val animate = state.isAtLeast(Lifecycle.State.RESUMED) &&
        !app.pulse.ui.LocalPulseReducedMotion.current && !app.pulse.ui.PulseMotionGate.quiet
    val gentle = app.pulse.ui.LocalPulseGentleMotion.current
    val signature = if (preview) aura + ":" + style?.mood else aura
    val reveal = remember { Animatable(1f) }
    var presented by remember { mutableStateOf<String?>(null) }
    var touch by remember(signature, animate, gentle) { mutableStateOf(0L) }
    LaunchedEffect(signature, touch, animate, gentle) {
        val opening = presented != signature && (preview || aura == "pulse")
        presented = signature
        if (animate && (opening || touch > 0L)) {
            reveal.snapTo(0f)
            reveal.animateTo(1f, tween(if (gentle) 570 else if (aura == "diamond") 980 else 760, easing = LinearOutSlowInEasing))
        } else reveal.snapTo(1f)
    }
    val surface = if (aura == "diamond" && animate) modifier
        .clip(CircleShape)
        .semantics { contentDescription = "Diamond aura" }
        .clickable(role = Role.Button, onClickLabel = "Send light around the aura") { touch++ }
    else modifier
    Canvas(surface) {
        val radius = size.minDimension / 2f - 3.dp.toPx()
        if (radius <= 2.dp.toPx()) return@Canvas
        fun point(angle: Float, distance: Float): Offset {
            val theta = Math.toRadians(angle.toDouble())
            return center + Offset(kotlin.math.cos(theta).toFloat(), kotlin.math.sin(theta).toFloat()) * distance
        }
        fun rim(color: Color, angle: Float, sweep: Float, r: Float, width: Float) {
            drawArc(color, angle, sweep, false, topLeft = center - Offset(r, r), size = Size(r * 2, r * 2),
                style = Stroke(width.dp.toPx(), cap = androidx.compose.ui.graphics.StrokeCap.Round))
        }
        val inner = radius - 2.dp.toPx()
        val p = if (animate) reveal.value else 1f
        val glow = (1f - kotlin.math.abs(p * 2f - 1f)).coerceIn(0f, 1f)
        drawCircle(Color(0xFF1C1823).copy(alpha = .83f), radius, style = Stroke(3.2.dp.toPx()))
        drawCircle(tint.copy(alpha = .77f), radius, style = Stroke(1.1.dp.toPx()))
        drawCircle(tint.copy(alpha = .32f), inner, style = Stroke(.7.dp.toPx()))
        val count = if (aura in setOf("diamond", "pulse")) 8 else 4
        repeat(count) { i ->
            val d = -90f + (360f / count) * i
            val short = i % 2 == 1
            val width = if (short) 2.4f else 3.8f
            val tip = point(d, radius + .9.dp.toPx())
            val path = Path().apply {
                moveTo(tip.x, tip.y)
                listOf(point(d + width, radius), point(d, inner - 1.dp.toPx()), point(d - width, radius)).forEach {
                    lineTo(it.x, it.y)
                }
                close()
            }
            drawPath(path, tint.copy(alpha = if (short) .57f else .92f))
            if (!short) drawLine(Color.White.copy(alpha = .42f), tip, point(d - width, radius), .65.dp.toPx())
        }
        rim(tint.copy(alpha = .85f), 202f, 31f, inner, 1.15f)
        rim(Color.White.copy(alpha = .48f), 204f, 15f, radius, .82f)
        if (glow > 0f) {
            val heading = (if (gentle) -121f else -142f) + (if (gentle) 163f else 285f) * p
            rim(tint.copy(alpha = .52f * glow), heading - 44f, 54f, inner, 1.7f)
            rim(Color.White.copy(alpha = .9f * glow), heading, 14f, radius, 1.8f)
        }
    }
}

private fun moodEtching(mood: String): List<List<Offset>> = when (mood) {
    "calm" -> listOf(listOf(Offset(3f, 10f), Offset(7f, 8f), Offset(12f, 10f), Offset(17f, 12f), Offset(21f, 10f)), listOf(Offset(3f, 15f), Offset(7f, 13f), Offset(12f, 15f), Offset(17f, 17f), Offset(21f, 15f)))
    "joyful" -> listOf(listOf(Offset(12f, 3f), Offset(14.4f, 9.6f), Offset(21f, 12f), Offset(14.4f, 14.4f), Offset(12f, 21f), Offset(9.6f, 14.4f), Offset(3f, 12f), Offset(9.6f, 9.6f), Offset(12f, 3f)))
    "reflective" -> listOf(listOf(Offset(4f, 9f), Offset(12f, 4f), Offset(20f, 9f)), listOf(Offset(4f, 15f), Offset(12f, 20f), Offset(20f, 15f)), listOf(Offset(8f, 12f), Offset(16f, 12f)))
    "focused" -> listOf(listOf(Offset(12f, 4f), Offset(20f, 12f), Offset(12f, 20f), Offset(4f, 12f), Offset(12f, 4f)), listOf(Offset(12f, 9f), Offset(12f, 15f)), listOf(Offset(9f, 12f), Offset(15f, 12f)))
    "dreamy" -> listOf(listOf(Offset(17f, 5f), Offset(12f, 4f), Offset(7f, 7f), Offset(5f, 12f), Offset(7f, 17f), Offset(12f, 20f), Offset(17f, 19f), Offset(13f, 16f), Offset(11f, 12f), Offset(13f, 8f), Offset(17f, 5f)))
    "vibrant" -> listOf(listOf(Offset(14f, 3f), Offset(5f, 13f), Offset(11f, 13f), Offset(10f, 21f), Offset(19f, 10f), Offset(13f, 10f), Offset(14f, 3f)))
    "dark" -> listOf(listOf(Offset(4f, 12f), Offset(8f, 6f), Offset(16f, 6f), Offset(20f, 12f), Offset(16f, 18f), Offset(8f, 18f), Offset(4f, 12f)), listOf(Offset(8f, 12f), Offset(16f, 12f)))
    "dreamcore" -> listOf(listOf(Offset(4f, 18f), Offset(4f, 9f), Offset(8f, 6f), Offset(12f, 9f), Offset(12f, 18f)), listOf(Offset(12f, 18f), Offset(12f, 9f), Offset(16f, 6f), Offset(20f, 9f), Offset(20f, 18f)), listOf(Offset(8f, 18f), Offset(16f, 18f)))
    else -> emptyList()
}

@Composable
private fun MoodAvatarMark(mood: String, animationEntitled: Boolean, modifier: Modifier = Modifier, label: Boolean) {
    val phase by LocalLifecycleOwner.current.lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    val canMove = animationEntitled && phase.isAtLeast(Lifecycle.State.RESUMED) &&
        !app.pulse.ui.LocalPulseReducedMotion.current && !app.pulse.ui.PulseMotionGate.quiet
    val sweep = remember { Animatable(1f) }
    var shown by remember { mutableStateOf<String?>(null) }
    LaunchedEffect(mood, canMove) {
        val fresh = mood != shown
        shown = mood
        if (canMove && fresh) {
            sweep.snapTo(0f)
            sweep.animateTo(1f, tween(580, easing = LinearOutSlowInEasing))
        } else sweep.snapTo(1f)
    }
    val paths = remember(mood) { moodEtching(mood) }
    if (paths.isEmpty()) return
    val tint = profileMoodTint(mood).let { if (mood == "dark") Color(0xFFBAAACE) else it }
    val description = if (label) Modifier.semantics { contentDescription = "Profile mood: ${human(mood)}" } else Modifier
    Canvas(modifier.size(27.dp).then(description)) {
        val r = size.minDimension / 2f
        fun point(x: Float, y: Float) = center + Offset(x - 12f, y - 12f) * (r / 15f)
        val frame = listOf(point(12f, -2f), point(23f, 4f), point(23f, 20f), point(12f, 26f), point(1f, 20f), point(1f, 4f))
        val seal = Path().apply {
            moveTo(frame.first().x, frame.first().y)
            frame.drop(1).forEach { lineTo(it.x, it.y) }
            close()
        }
        drawPath(seal, Color(0xFF201D28))
        drawPath(seal, tint.copy(alpha = .66f), style = Stroke(.85.dp.toPx()))
        val progress = if (canMove) sweep.value else 1f
        val gloss = (1f - kotlin.math.abs(progress * 2f - 1f)) * .55f
        if (gloss > 0f) drawLine(Color.White.copy(alpha = gloss), frame[0], frame[1], 1.dp.toPx())
        for (line in paths) {
            val ink = Path().apply {
                val first = point(line.first().x, line.first().y)
                moveTo(first.x, first.y)
                line.drop(1).forEach { val p = point(it.x, it.y); lineTo(p.x, p.y) }
            }
            drawPath(ink, tint, style = Stroke(1.2.dp.toPx(), cap = androidx.compose.ui.graphics.StrokeCap.Round,
                join = androidx.compose.ui.graphics.StrokeJoin.Round))
        }
    }
}

internal fun profileMoodTint(mood: String?): Color = when (mood) {
    "calm" -> Color(0xFFBDD2C8)
    "joyful" -> Color(0xFFE6B678)
    "reflective" -> Color(0xFF8099BD)
    "focused" -> Color(0xFFB9C4A4)
    "dreamy" -> Color(0xFFC3A0CC)
    "vibrant" -> Color(0xFFEB986E)
    "dark" -> Color(0xFF29213F)
    "dreamcore" -> Color(0xFF9892CA)
    else -> Color.Transparent
}

private enum class ProfileActivityStamp(val value: String, val sharedLabel: String, val routes: List<FloatArray>) {
    ANUXEVE("anuxeve", "Using Anuxeve", listOf(floatArrayOf(3f, 12f, 8f, 5f, 12f, 8f, 16f, 5f, 21f, 12f, 16f, 19f, 12f, 16f, 8f, 19f, 3f, 12f), floatArrayOf(8f, 12f, 12f, 8f, 16f, 12f, 12f, 16f, 8f, 12f))),
    PROFILE_AUDIO("profile-audio", "Listening to profile audio", listOf(floatArrayOf(5f, 15f, 5f, 9f, 6.4f, 6f, 9f, 4.4f, 12f, 4f, 15f, 4.4f, 17.6f, 6f, 19f, 9f, 19f, 15f), floatArrayOf(5f, 16f, 8f, 16f, 8f, 11f, 5f, 11f), floatArrayOf(19f, 16f, 16f, 16f, 16f, 11f, 19f, 11f))),
    GAME("declared-game", "Playing a game · shared by this person", listOf(floatArrayOf(4f, 10f, 8f, 7f, 16f, 7f, 20f, 10f, 21f, 16f, 18.5f, 18f, 15f, 15f, 9f, 15f, 5.5f, 18f, 3f, 16f, 4f, 10f), floatArrayOf(7f, 11f, 11f, 11f), floatArrayOf(9f, 9f, 9f, 13f), floatArrayOf(15f, 11f, 15.3f, 11f), floatArrayOf(18f, 11f, 18.3f, 11f))),
    MUSIC("declared-music", "Listening to music · shared by this person", listOf(floatArrayOf(5f, 13f, 5f, 15f), floatArrayOf(8.5f, 9f, 8.5f, 17f), floatArrayOf(12f, 5f, 12f, 19f), floatArrayOf(15.5f, 9f, 15.5f, 17f), floatArrayOf(19f, 13f, 19f, 15f))),
    ;

    companion object {
        fun forValue(value: String?) = entries.firstOrNull { it.value == value }
    }
}

@Composable
private fun ProfileActivityBadge(
    stamp: ProfileActivityStamp, label: String, timer: String? = null, temporary: Boolean = false,
    modifier: Modifier = Modifier,
) {
    val phase by LocalLifecycleOwner.current.lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    val gentle = app.pulse.ui.LocalPulseGentleMotion.current
    val motion = phase == Lifecycle.State.RESUMED && !app.pulse.ui.LocalPulseReducedMotion.current &&
        !app.pulse.ui.PulseMotionGate.quiet
    var shown by remember { mutableStateOf<ProfileActivityStamp?>(null) }
    val glint = remember { Animatable(1f) }
    LaunchedEffect(stamp, motion, gentle) {
        val changed = shown != null && shown != stamp
        shown = stamp
        if (motion && changed) {
            glint.snapTo(0f)
            glint.animateTo(1f, tween(if (gentle) 330 else 540, easing = LinearOutSlowInEasing))
        } else glint.snapTo(1f)
    }
    val ink = MaterialTheme.colorScheme.onSurfaceVariant
    val accent = MaterialTheme.colorScheme.primary
    Row(modifier = modifier
        .clip(RoundedCornerShape(10.dp))
        .background(MaterialTheme.colorScheme.surfaceVariant.copy(alpha = .50f))
        .padding(horizontal = 8.dp, vertical = 4.dp)
        .semantics(mergeDescendants = true) {},
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        Canvas(Modifier.size(22.dp)) {
            val dimension = size.minDimension
            val scale = dimension / 24f
            fun point(x: Float, y: Float) = center + Offset(x - 12f, y - 12f) * scale
            val border = Path().apply {
                val first = point(12f, 1f); moveTo(first.x, first.y)
                for ((x, y) in listOf(22f to 6f, 22f to 18f, 12f to 23f, 2f to 18f, 2f to 6f)) {
                    val p = point(x, y); lineTo(p.x, p.y)
                }
                close()
            }
            drawPath(border, accent.copy(alpha = .13f))
            drawPath(border, ink.copy(alpha = .44f), style = Stroke(.7.dp.toPx()))
            val progress = if (motion) glint.value else 1f
            val light = (1f - kotlin.math.abs(progress * 2f - 1f)) * .82f
            if (light > 0f) drawLine(accent.copy(alpha = light), point(12f, 1f), point(22f, 6f), 1.5.dp.toPx())
            for (route in stamp.routes) {
                val line = Path().apply {
                    val first = point(route[0], route[1]); moveTo(first.x, first.y)
                    for (i in 2 until route.size step 2) {
                        val p = point(route[i], route[i+1]); lineTo(p.x, p.y)
                    }
                }
                drawPath(line, ink, style = Stroke(1.dp.toPx(), cap = androidx.compose.ui.graphics.StrokeCap.Round,
                    join = androidx.compose.ui.graphics.StrokeJoin.Round))
            }
        }
        Column {
            Text(label, style = MaterialTheme.typography.bodySmall, color = ink)
            if (temporary) Text(timer?.let { "Expires in $it" } ?: "Temporary",
                style = MaterialTheme.typography.labelSmall.copy(fontFamily = if (timer != null) FontFamily.Monospace else null),
                color = ink)
        }
    }
}

@Composable
internal fun NativeActivityPresencePanel(repository:PulseRepository,viewer:String,subject:String,modifier:Modifier=Modifier){
    val epoch=repository.attachmentSessionKey()
    val account=remember(repository,epoch,viewer){repository.boundToCurrentAccount()}
    val lifecycle=LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    val scope=rememberCoroutineScope()
    val own=viewer==subject
    var status by remember(account,epoch,subject){mutableStateOf<app.pulse.protocol.AnuxeveActivityPresence?>(null)}
    var badgeDeadline by remember(account,epoch,subject){mutableStateOf<Long?>(null)}
    var manualDeadline by remember(account,epoch,subject){mutableStateOf<Long?>(null)}
    var manualSeconds by remember(account,epoch,subject){mutableStateOf<Int?>(null)}
    var manualReview by remember(account,epoch,subject){mutableStateOf<Pair<String,Long>?>(null)}
    var pendingManual by remember(account,epoch,subject){mutableStateOf<Triple<String,Long,String>?>(null)}
    var pending by remember(account,epoch,subject){mutableStateOf<Triple<Boolean,Long,String>?>(null)}
    var busy by remember(account,epoch,subject){mutableStateOf(false)}
    var reviewRevision by remember(account,epoch,subject){mutableStateOf<Long?>(null)}
    var failed by remember(account,epoch,subject){mutableStateOf(false)}
    var unavailable by remember(account,epoch,subject){mutableStateOf(false)}
    var retry by remember(account,epoch,subject){mutableStateOf(0)}
    fun current()=epoch!=null&&repository.attachmentSessionKey()==epoch&&account.viewerId==viewer
    DisposableEffect(lifecycle,account,epoch,subject){
        val observer=LifecycleEventObserver { _, event ->
            if(event==Lifecycle.Event.ON_PAUSE){
                reviewRevision=null
                manualReview=null
                badgeDeadline=null
                manualDeadline=null
                manualSeconds=null
                status=null
            }
        }
        lifecycle.addObserver(observer)
        onDispose{lifecycle.removeObserver(observer)}
    }
    LaunchedEffect(account,epoch,subject,lifecycle,busy,retry){
        if(busy)return@LaunchedEffect
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED){
            try{
                while(current()){
                    val started=android.os.SystemClock.elapsedRealtime()
                    val result=account.nativeActivity(subject)
                    currentCoroutineContext().ensureActive()
                    if(!current())break
                    val receipt=result.getOrNull()
                    if(own){
                        manualDeadline=receipt?.manualDisplayForSeconds?.let{started+it*1_000L}
                        status=receipt
                    }else{
                        val deadline=receipt?.displayForSeconds?.let{started+it*1_000L}
                        badgeDeadline=deadline?.takeIf{receipt?.activity!=null&&it>android.os.SystemClock.elapsedRealtime()}
                        status=receipt.takeIf{badgeDeadline!=null}
                    }
                    unavailable=own&&receipt==null
                    if(receipt==null){reviewRevision=null;manualReview=null}
                    if(own&&receipt!=null){
                        val attempt=pending
                        val revision=receipt.revision
                        if(attempt!=null&&revision!=null&&revision>attempt.second){
                            failed=receipt.operationId!=attempt.third||revision!=attempt.second+1||
                                receipt.sharing!=attempt.first
                            pending=null
                        }
                        val manual=pendingManual
                        if(manual!=null&&revision!=null&&revision>manual.second){
                            failed=receipt.operationId!=manual.third||revision!=manual.second+1||
                                receipt.manualActivity!=manual.first.takeUnless{it=="none"}||
                                receipt.sharing!=true||receipt.eligible!=true
                            pendingManual=null
                        }
                        if(receipt.eligible!=true||receipt.sharing!=false||reviewRevision!=revision)reviewRevision=null
                        if(receipt.eligible!=true||receipt.sharing!=true||manualReview?.second!=revision)manualReview=null
                    }
                    delay(if(own)15_000L else 10_000L)
                }
            }finally{
                if(!own){status=null;badgeDeadline=null}
            }
        }
    }
    LaunchedEffect(account,epoch,subject,badgeDeadline){
        val deadline=badgeDeadline?:return@LaunchedEffect
        delay((deadline-android.os.SystemClock.elapsedRealtime()).coerceAtLeast(0L))
        if(badgeDeadline==deadline){status=null;badgeDeadline=null}
    }
    LaunchedEffect(account,epoch,subject,manualDeadline,phase){
        val deadline=manualDeadline
        if(deadline==null||!phase.isAtLeast(Lifecycle.State.RESUMED)){ manualSeconds=null;return@LaunchedEffect }
        while(current()){
            val remainder=(deadline-android.os.SystemClock.elapsedRealtime()).coerceAtLeast(0L)
            manualSeconds=((remainder+999L)/1_000L).toInt()
            if(remainder==0L)break
            delay(((remainder-1L)%1_000L)+1L)
        }
    }
    fun setSharing(enabled:Boolean,reviewedRevision:Long?=null){
        val receipt=status?:return
        val revision=receipt.revision?:return
        if(!own||!current()||busy||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return
        if(enabled&&(receipt.eligible!=true||receipt.sharing!=false||reviewedRevision!=revision))return
        if(!enabled&&receipt.sharing!=true)return
        val attempt=pending?.takeIf{it.first==enabled&&it.second==revision}
            ?:Triple(enabled,revision,java.util.UUID.randomUUID().toString())
        pendingManual=null;pending=attempt;busy=true;failed=false
        scope.launch {
            try{
                val result=account.setNativeActivitySharing(attempt.first,attempt.second,attempt.third)
                currentCoroutineContext().ensureActive()
                if(!current()||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return@launch
                result.onSuccess{status=it;manualDeadline=null;pending=null;unavailable=false}.onFailure{status=null;failed=true;retry++}
            }finally{busy=false}
        }
    }
    fun label(kind:String):String=when(kind){
        "declared-game"->"Playing a game"
        "declared-music"->"Listening to music"
        else->"Clear temporary activity"
    }
    fun applyManual(kind:String,reviewed:Long){
        val receipt=status?:return
        if(!own||!current()||busy||receipt.revision!=reviewed||receipt.sharing!=true||receipt.eligible!=true||
            receipt.manualActivityVersion!=1||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return
        val attempt=pendingManual?.takeIf{it.first==kind&&it.second==reviewed}
            ?:Triple(kind,reviewed,java.util.UUID.randomUUID().toString())
        manualReview=null;busy=true;failed=false
        scope.launch{
            try{
                if(!current()||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return@launch
                pending=null
                pendingManual=attempt
                val started=android.os.SystemClock.elapsedRealtime()
                val result=account.setNativeManualActivity(kind,reviewed,attempt.third)
                currentCoroutineContext().ensureActive()
                if(!current()||!lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))return@launch
                result.onSuccess{
                    manualDeadline=it.manualDisplayForSeconds?.let{seconds->started+seconds*1_000L}
                    status=it;pendingManual=null;unavailable=false
                }.onFailure{status=null;manualDeadline=null;failed=true;retry++}
            }finally{busy=false}
        }
    }
    if(!own){
        val deadline=badgeDeadline?:return
        if(!current()||!phase.isAtLeast(Lifecycle.State.RESUMED)||deadline<=android.os.SystemClock.elapsedRealtime())return
        val stamp = ProfileActivityStamp.forValue(status?.activity) ?: return
        ProfileActivityBadge(stamp, stamp.sharedLabel, modifier = modifier)
        return
    }
    val state=status
    Column(modifier.fillMaxWidth().padding(vertical=8.dp)){
        Text("Activity status",style=MaterialTheme.typography.titleSmall)
        if(state!=null){
            Text(when{
                state.eligible!=true&&state.sharing==true->"Activity isn’t shared while your presence is hidden. Check this setting again if you make your presence visible."
                state.eligible!=true->"Unavailable while your presence is hidden."
                state.sharing==true->"Your connections can see when you’re using Anuxeve or listening to profile audio."
                else->"Off. Your connections don’t see your current activity."
            },style=MaterialTheme.typography.bodySmall)
            if(state.sharing==true)TextButton(onClick={setSharing(false)},enabled=!busy&&phase.isAtLeast(Lifecycle.State.RESUMED)){Text("Turn off sharing")}
            if(state.sharing==true&&state.eligible==true&&state.manualActivityVersion==1&&state.revision!=null){
                val remaining = manualSeconds.takeIf { state.manualDisplayForSeconds != null }
                val timerValid = state.manualDisplayForSeconds == null ||
                    (remaining != null && remaining > 0 && (manualDeadline ?: 0L) > android.os.SystemClock.elapsedRealtime())
                val currentLabel = state.manualActivity.takeIf { timerValid }
                ProfileActivityStamp.forValue(currentLabel)?.let { stamp ->
                    val timer = remaining?.let { (it / 60).toString() + ":" + (it % 60).toString().padStart(2, '0') }
                    ProfileActivityBadge(stamp, label(currentLabel.orEmpty()), timer, temporary = true)
                }
                Text("Choose a temporary activity. Anuxeve won’t look at other apps.",style=MaterialTheme.typography.bodySmall)
                listOf("declared-game","declared-music").forEach{kind->
                    TextButton(enabled=!busy&&phase.isAtLeast(Lifecycle.State.RESUMED),onClick={
                        state.revision?.let{manualReview=kind to it}
                    }){Text(label(kind))}
                }
                if(currentLabel!=null)TextButton(enabled=!busy&&phase.isAtLeast(Lifecycle.State.RESUMED),onClick={
                    state.revision?.let{applyManual("none",it)}
                }){Text("Clear temporary activity")}
            }
            if(state.sharing==false&&state.eligible==true)TextButton(onClick={reviewRevision=state.revision},enabled=!busy&&phase.isAtLeast(Lifecycle.State.RESUMED)){Text("Share activity")}
        } else if(unavailable&&!failed){
            Text("Activity status couldn’t be loaded.",style=MaterialTheme.typography.bodySmall)
            TextButton(onClick={retry++},enabled=!busy){Text("Retry")}
        } else if(!failed){
            Text("Loading activity status…",style=MaterialTheme.typography.bodySmall)
        }
        if(failed){
            Text("Change not confirmed.",color=MaterialTheme.colorScheme.error)
            TextButton(onClick={retry++}){Text("Refresh activity status")}
        }
        if(busy)LinearProgressIndicator(Modifier.fillMaxWidth())
    }
    manualReview?.takeIf{phase.isAtLeast(Lifecycle.State.RESUMED)}?.let{(kind,revision)->
        AlertDialog(onDismissRequest={manualReview=null},title={Text("Share temporary activity?")},
            text={Text("Accepted connections can see “"+label(kind)+"” for up to 10 minutes. You can clear it sooner.")},
            confirmButton={TextButton(onClick={applyManual(kind,revision)}){Text("Share for 10 minutes")}},
            dismissButton={TextButton(onClick={manualReview=null}){Text("Cancel")}})
    }
    reviewRevision?.takeIf{phase.isAtLeast(Lifecycle.State.RESUMED)}?.let{revision->
        AlertDialog(onDismissRequest={reviewRevision=null},title={Text("Share your Anuxeve activity?")},
            text={Text("Accepted connections can see when you’re using Anuxeve or listening to profile audio. Anuxeve never reads other apps, music titles, or private messages for this.")},
            confirmButton={TextButton(onClick={reviewRevision=null;setSharing(true,revision)}){Text("Share activity")}},
            dismissButton={TextButton(onClick={reviewRevision=null}){Text("Cancel")}})
    }
}

/** Keep the Mirror treatment; Standard shares the same lifecycle and motion renderer. */
@Composable
internal fun PremiumProfileHandle(text: String, color: Color, size: androidx.compose.ui.unit.TextUnit,
    weight: FontWeight, enabled: Boolean) {
    app.pulse.ui.ScopedPremiumHandle(text, color, BotanicalChrome.text, size, weight, enabled)
}

@Composable
internal fun profileStatusMotion(effect: String?, tint: Color, scope: String, glyph: String?, text: String?): Modifier {
    val lifecycleState by LocalLifecycleOwner.current.lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    val enabled = (effect == "glimmer" || effect == "bloom") &&
        lifecycleState.isAtLeast(Lifecycle.State.RESUMED) &&
        !app.pulse.ui.LocalPulseReducedMotion.current && !app.pulse.ui.PulseMotionGate.quiet
    val gentle = app.pulse.ui.LocalPulseGentleMotion.current
    val key = Triple(effect, glyph, text)
    val progress = remember(scope, key) { Animatable(1f) }
    var played by remember(scope) { mutableStateOf<Triple<String?, String?, String?>?>(null) }
    LaunchedEffect(scope, key, enabled, gentle) {
        val fresh = played != key
        played = key
        if (enabled && fresh) {
            progress.snapTo(0f)
            progress.animateTo(1f, tween(if (gentle) 500 else if (effect == "bloom") 920 else 760, easing = LinearEasing))
        } else progress.snapTo(1f)
    }
    return Modifier.drawWithContent {
        drawContent()
        if (!enabled || played != key || size.width <= 0f) return@drawWithContent
        val t = progress.value
        if (t <= 0f || t >= 1f) return@drawWithContent
        val line = minOf(4.dp.toPx(), size.height)
        val y = size.height - line / 2f
        val bloom = effect == "bloom"
        val amount = (1f - kotlin.math.abs(t * 2f - 1f)).coerceIn(0f, 1f)
        val ink = tint.copy(alpha = amount * if (gentle) .45f else .82f)
        val center = if (bloom) size.width * .5f else size.width * (.08f + t * .84f)
        val reach = minOf(size.width * .42f, (if (bloom) 72.dp else 30.dp).toPx())
        val path = Path()
        for (side in listOf(-1f, 1f)) {
            val end = (center + side * reach * (if (bloom) .26f + .74f * t else 1f)).coerceIn(0f, size.width)
            val bow = if (gentle) 0f else line * .45f * (if (side < 0) 1f else -1f)
            path.moveTo(center, y)
            path.quadraticBezierTo((center + end) / 2f, y + bow, end, y)
        }
        drawPath(path, ink, style = Stroke(.8.dp.toPx(), cap = androidx.compose.ui.graphics.StrokeCap.Round))
        if (!gentle) {
            val tip = minOf(1.8.dp.toPx(), line / 2f, center, size.width - center)
            val facet = Path().apply {
                moveTo(center, y - tip); lineTo(center + tip, y); lineTo(center, y + tip)
                lineTo(center - tip, y); close()
            }
            drawPath(facet, ink)
        }
    }
}
