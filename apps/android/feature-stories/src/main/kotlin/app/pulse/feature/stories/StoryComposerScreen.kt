package app.pulse.feature.stories

import app.pulse.ui.PulseIcons
import android.content.Context
import android.net.Uri
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas as BitmapCanvas
import android.graphics.ColorMatrix
import android.graphics.ColorMatrixColorFilter
import android.graphics.Paint
import java.io.ByteArrayOutputStream
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import androidx.compose.foundation.horizontalScroll
import androidx.compose.material3.FilterChip
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.material3.TextField
import androidx.compose.material3.TextFieldDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import app.pulse.core.media.PulseMedia
import coil.compose.AsyncImage
import kotlinx.coroutines.launch
import kotlinx.coroutines.Job
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.cancelChildren

private enum class PhotoFilter(val label:String) {
    ORIGINAL("Original"), WARM("Warm"), COOL("Cool"), MONO("Mono")
}

private enum class PhotoSticker(val label:String){NONE("None"),STAR("Star"),HEART("Heart"),MOON("Moon")}
private data class StickerPlacement(val x:Float=1f,val y:Float=1f,val size:Float=.09f)

private suspend fun renderStoryFilter(source:String, filter:PhotoFilter, sticker:PhotoSticker,placement:StickerPlacement):String = withContext(Dispatchers.Default) {
    if(filter==PhotoFilter.ORIGINAL&&sticker==PhotoSticker.NONE)return@withContext source
    val bytes=android.util.Base64.decode(source.substringAfter(','),android.util.Base64.DEFAULT)
    val original=BitmapFactory.decodeByteArray(bytes,0,bytes.size) ?: error("Could not decode photo")
    try {
        require(original.width in 1..1280 && original.height in 1..1280){"Photo size exceeded preparation limit"}
        val result=Bitmap.createBitmap(original.width,original.height,Bitmap.Config.ARGB_8888)
        try{
            val matrix=when(filter){
                PhotoFilter.WARM->ColorMatrix(floatArrayOf(1.06f,0f,0f,0f,5f, 0f,1.01f,0f,0f,1f, 0f,0f,.91f,0f,0f, 0f,0f,0f,1f,0f))
                PhotoFilter.COOL->ColorMatrix(floatArrayOf(.92f,0f,0f,0f,0f, 0f,1.01f,0f,0f,1f, 0f,0f,1.08f,0f,5f, 0f,0f,0f,1f,0f))
                PhotoFilter.MONO->ColorMatrix().apply{setSaturation(0f)}
                else->ColorMatrix()
            }
            BitmapCanvas(result).drawBitmap(original,0f,0f,Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG).apply{colorFilter=ColorMatrixColorFilter(matrix)})
            if(sticker!=PhotoSticker.NONE){
                val canvas=BitmapCanvas(result)
                val radius=minOf(result.width,result.height)*placement.size.coerceIn(.04f,.18f)
                val margin=radius*1.35f
                canvas.save()
                canvas.translate(margin+(result.width-2*margin)*placement.x.coerceIn(0f,1f),margin+(result.height-2*margin)*placement.y.coerceIn(0f,1f))
                canvas.scale(radius,radius)
                val paint=Paint(Paint.ANTI_ALIAS_FLAG)
                paint.color=0xDD172638.toInt();canvas.drawCircle(0f,0f,1f,paint)
                paint.color=when(sticker){PhotoSticker.HEART->0xFFF0A0AE.toInt();PhotoSticker.MOON->0xFFF0E8CB.toInt();else->0xFFFFD37E.toInt()}
                val shape=android.graphics.Path()
                when(sticker){
                    PhotoSticker.STAR->{
                        for(i in 0 until 10){val a=2*Math.PI*i/10-Math.PI/2;val r=if(i%2==0).73f else .32f;val x=(kotlin.math.cos(a)*r).toFloat();val y=(kotlin.math.sin(a)*r).toFloat();if(i==0)shape.moveTo(x,y)else shape.lineTo(x,y)}
                    }
                    PhotoSticker.HEART->{shape.moveTo(0f,.65f);shape.cubicTo(-.9f,-.05f,-.87f,-.75f,-.34f,-.58f);shape.cubicTo(-.18f,-.56f,-.08f,-.4f,0f,-.28f);shape.cubicTo(.08f,-.4f,.18f,-.56f,.34f,-.58f);shape.cubicTo(.87f,-.75f,.9f,-.05f,0f,.65f)}
                    PhotoSticker.MOON->{shape.moveTo(.25f,-.74f);shape.cubicTo(-.77f,-.83f,-.95f,.48f,-.12f,.72f);shape.cubicTo(.28f,.83f,.59f,.57f,.7f,.26f);shape.cubicTo(-.04f,.53f,-.4f,-.24f,.25f,-.74f)}
                    else->Unit
                }
                shape.close();canvas.drawPath(shape,paint);canvas.restore()
            }
            currentCoroutineContext().ensureActive()
            val output=ByteArrayOutputStream()
            check(result.compress(Bitmap.CompressFormat.JPEG,82,output)){"Could not encode filtered photo"}
            "data:image/jpeg;base64,"+android.util.Base64.encodeToString(output.toByteArray(),android.util.Base64.NO_WRAP)
        }finally{result.recycle()}
    }finally{original.recycle()}
}

private val Zinc700 = Color(0xFF3F3F46)
private val Zinc800 = Color(0xFF27272A)
private val Emerald600 = Color(0xFFC9762B) // EMB-B ember
private val Rose500 = Color(0xFFEF4444)

/**
 * Image → downscaled JPEG data-URL - the EXACT ≤1280px q0.82 wire policy.
 * Delegates to the same bounded, orientation-aware preparation as chat and camera.
 * Policy constants remain in [PulseMedia]; decoder ownership is shared in :ui.
 */
object StoryMedia {
    suspend fun imageToDataUrl(context: Context, uri: Uri): Result<String> =
        app.pulse.ui.media.ImagePreparation.imageToDataUrl(context, uri)

    suspend fun videoBytes(context: Context, uri: Uri): ByteArray = readStoryMP4(context, uri)
}

/**
 * Full-screen story composer (Wave 4): Text/Photo pill toggle, hard 280-char
 * caption with live counter, 8 gradient swatches (text mode), explicit Post
 * button (Enter inserts a newline - never send-on-Enter), photo pick →
 * compress → upload → preview + optional caption, spinner states and
 * user-visible errors. Success closes via [onPublished].
 */
@Composable
fun StoryComposerScreen(
    onPublished: () -> Unit,
    onClose: () -> Unit,
    storiesVm: StoriesViewModel,
) {
    val owner = storiesVm.composerSession()?.owner
    androidx.compose.runtime.key(owner) {
        OwnedStoryComposerScreen(onPublished, onClose, storiesVm)
    }
}

@Composable
private fun OwnedStoryComposerScreen(onPublished: () -> Unit, onClose: () -> Unit, storiesVm: StoriesViewModel) {
    var cs by remember { mutableStateOf(ComposerState()) }
    var localPreview by remember { mutableStateOf<ByteArray?>(null) }
    var originalPhoto by remember { mutableStateOf<String?>(null) }
    var photoFilter by remember { mutableStateOf(PhotoFilter.ORIGINAL) }
    var photoSticker by remember { mutableStateOf(PhotoSticker.NONE) }
    var music by remember { mutableStateOf("none") }
    var videoSticker by remember { mutableStateOf("none") }
    var videoFilter by remember { mutableStateOf("original") }
    var placement by remember {mutableStateOf(StickerPlacement())}
    var placementDraft by remember {mutableStateOf(StickerPlacement())}
    var photoJob by remember { mutableStateOf<Job?>(null) }
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val session = remember { storiesVm.composerSession() }
    var canPickVideo by remember { mutableStateOf(false) }
    androidx.compose.runtime.LaunchedEffect(session) {
        if (session != null) canPickVideo = storiesVm.supportsVideoStories(session)
    }

    val photoPicker = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { uri ->
        if (uri != null && !cs.posting && cs.mode == ComposerState.Mode.PHOTO && session != null) {
            photoJob?.cancel()
            cs = cs.withUploading(true)
            photoJob = scope.launch {
                try {
                    val dataUrl = StoryMedia.imageToDataUrl(context, uri).getOrThrow()
                    currentCoroutineContext().ensureActive()
                    val path = storiesVm.uploadStoryImage(dataUrl, session).getOrThrow()
                    currentCoroutineContext().ensureActive()
                    if (!storiesVm.acceptsComposer(session)) return@launch
                    localPreview = android.util.Base64.decode(dataUrl.substringAfter(','), android.util.Base64.DEFAULT)
                    originalPhoto = dataUrl
                    photoFilter = PhotoFilter.ORIGINAL
                    photoSticker = PhotoSticker.NONE
                    placement=StickerPlacement();placementDraft=placement
                    cs = cs.withImage(path).withUploading(false)
                } catch (cancelled: CancellationException) { throw cancelled
                } catch (failure: Exception) {
                    if (storiesVm.acceptsComposer(session)) cs = cs.withUploading(false)
                        .withError(failure.message ?: "Couldn't upload that photo. Any previous photo is kept.")
                }
            }
        }
    }

    val videoPicker = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { uri ->
        if (uri != null && !cs.posting && cs.mode == ComposerState.Mode.VIDEO && session != null && canPickVideo) {
            photoJob?.cancel()
            cs = cs.withUploading(true)
            photoJob = scope.launch {
                try {
                    val bytes = readStoryMP4(context, uri)
                    currentCoroutineContext().ensureActive()
                    val path = storiesVm.uploadStoryVideo(bytes, java.util.UUID.randomUUID().toString(), session).getOrThrow()
                    currentCoroutineContext().ensureActive()
                    if (storiesVm.acceptsComposer(session) && cs.mode == ComposerState.Mode.VIDEO) {
                        cs = cs.withVideo(path).withUploading(false)
                    }
                } catch (cancelled: CancellationException) { throw cancelled }
                catch (failure: Exception) {
                    if (storiesVm.acceptsComposer(session) && cs.mode == ComposerState.Mode.VIDEO) {
                        cs = cs.withUploading(false).withError(failure.message ?: "Couldn’t upload that video.")
                    }
                }
            }
        }
    }

    fun applyFilter(next:PhotoFilter,sticker:PhotoSticker=photoSticker,requested:StickerPlacement=placement){
        val original=originalPhoto ?: return
        if(session==null||cs.posting||cs.uploading||(next==photoFilter&&sticker==photoSticker&&requested==placement))return
        photoJob?.cancel()
        cs=cs.withUploading(true)
        photoJob=scope.launch {
            try{
                val rendered=renderStoryFilter(original,next,sticker,requested)
                currentCoroutineContext().ensureActive()
                val path=storiesVm.uploadStoryImage(rendered,session).getOrThrow()
                currentCoroutineContext().ensureActive()
                if(!storiesVm.acceptsComposer(session))return@launch
                localPreview=android.util.Base64.decode(rendered.substringAfter(','),android.util.Base64.DEFAULT)
                photoFilter=next
                photoSticker=sticker
                placement=requested;placementDraft=requested
                cs=cs.withImage(path).withUploading(false)
            }catch(cancelled:CancellationException){throw cancelled}
            catch(failure:Exception){
                if(storiesVm.acceptsComposer(session))cs=cs.withUploading(false).withError("Couldn't apply that filter. Your previous photo is kept.")
            }
        }
    }

    fun post() {
        if (!cs.canPost || session == null) return
        val submitted = cs
        val selectedMusic = music
        val selectedSticker = if (submitted.mode == ComposerState.Mode.VIDEO) videoSticker else "none"
        val selectedFilter = if (submitted.mode == ComposerState.Mode.VIDEO) videoFilter else "original"
        cs = cs.withPosting(true)
        scope.launch {
            try {
                storiesVm.publishStory(submitted.caption,
                    if (submitted.mode == ComposerState.Mode.TEXT) submitted.background else null,
                    if (submitted.mode == ComposerState.Mode.PHOTO) submitted.imagePath else null, session, selectedMusic,
                    if (submitted.mode == ComposerState.Mode.VIDEO) submitted.videoPath else null, selectedSticker, selectedFilter).getOrThrow()
                currentCoroutineContext().ensureActive()
                if (storiesVm.acceptsComposer(session)) onPublished()
            } catch (cancelled: CancellationException) { throw cancelled
            } catch (failure: Exception) {
                if (storiesVm.acceptsComposer(session)) cs = cs.withPosting(false).withError(failure.message ?: "Could not post your status")
            }
        }
    }

    Box(Modifier.fillMaxSize().background(Color(0xFF09090B))) {
        Column(
            Modifier
                .fillMaxSize()
                .statusBarsPadding()
                .navigationBarsPadding()
                .padding(14.dp),
        ) {
            // Header: close + title + explicit Post.
            Row(verticalAlignment = Alignment.CenterVertically) {
                Box(
                    Modifier
                        .size(38.dp)
                        .clip(CircleShape)
                        .background(Zinc800)
                        .clickable { scope.coroutineContext.cancelChildren(); onClose() },
                    contentAlignment = Alignment.Center,
                ) {
                    Icon(PulseIcons.X, contentDescription = "Close composer", tint = Color.White, modifier = Modifier.size(20.dp))
                }
                Spacer(Modifier.width(10.dp))
                Text(
                    "New status",
                    color = Color.White,
                    fontSize = 17.sp,
                    fontWeight = FontWeight.SemiBold,
                    modifier = Modifier.weight(1f),
                )
                Button(
                    onClick = { post() },
                    enabled = cs.canPost && session != null,
                    shape = RoundedCornerShape(999.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = Emerald600, contentColor = Color.White),
                ) {
                    if (cs.posting) {
                        CircularProgressIndicator(
                            color = Color.White,
                            strokeWidth = 2.dp,
                            modifier = Modifier.size(16.dp),
                        )
                        Spacer(Modifier.width(8.dp))
                    }
                    Text("Post", fontSize = 14.sp, fontWeight = FontWeight.Bold)
                }
            }

            // Text / Photo pill toggle.
            Spacer(Modifier.height(12.dp))
            Row(
                Modifier
                    .clip(RoundedCornerShape(999.dp))
                    .background(Zinc800)
                    .padding(4.dp),
            ) {
                ModePill("Text", PulseIcons.Pencil, cs.mode == ComposerState.Mode.TEXT) {
                    if (!cs.posting) {
                        photoJob?.cancel()
                        cs = cs.withUploading(false).withMode(ComposerState.Mode.TEXT)
                    }
                }
                ModePill("Photo", PulseIcons.Camera, cs.mode == ComposerState.Mode.PHOTO) {
                    if (!cs.posting) {
                        photoJob?.cancel()
                        cs = cs.withUploading(false).withMode(ComposerState.Mode.PHOTO)
                        photoPicker.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly))
                    }
                }
                if (canPickVideo) {
                    ModePill("Video", PulseIcons.Camera, cs.mode == ComposerState.Mode.VIDEO) {
                        if (!cs.posting) {
                            photoJob?.cancel()
                            cs = cs.withUploading(false).withMode(ComposerState.Mode.VIDEO)
                            videoPicker.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.VideoOnly))
                        }
                    }
                }
            }

            Spacer(Modifier.height(12.dp))

            // Stage.
            when (cs.mode) {
                ComposerState.Mode.TEXT -> Box(
                    Modifier
                        .fillMaxWidth()
                        .weight(1f)
                        .clip(RoundedCornerShape(22.dp))
                        .background(brush = StoryPalette.gradient(cs.background)),
                    contentAlignment = Alignment.Center,
                ) {
                    TextField(
                        value = cs.caption,
                        onValueChange = { if (!cs.posting) cs = cs.withCaption(it) },
                        enabled = !cs.posting,
                        placeholder = {
                            Text(
                                "Type your status…",
                                color = Color.White.copy(alpha = 0.75f),
                                fontWeight = FontWeight.SemiBold,
                            )
                        },
                        textStyle = TextStyle(
                            color = Color.White,
                            fontSize = 22.sp,
                            lineHeight = 30.sp,
                            fontWeight = FontWeight.Bold,
                            textAlign = TextAlign.Center,
                        ),
                        colors = TextFieldDefaults.colors(
                            focusedContainerColor = Color.Transparent,
                            unfocusedContainerColor = Color.Transparent,
                            cursorColor = Color.White,
                            focusedIndicatorColor = Color.Transparent,
                            unfocusedIndicatorColor = Color.Transparent,
                        ),
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(horizontal = 20.dp),
                    )
                }

                ComposerState.Mode.PHOTO -> Box(
                    Modifier
                        .fillMaxWidth()
                        .weight(1f)
                        .clip(RoundedCornerShape(22.dp))
                        .background(Zinc800),
                    contentAlignment = Alignment.Center,
                ) {
                    val preview = localPreview ?: cs.imagePath?.let { storyImageUrl(it) }
                    when {
                        cs.uploading -> Column(horizontalAlignment = Alignment.CenterHorizontally) {
                            CircularProgressIndicator(color = Color.White.copy(alpha = 0.7f))
                            Spacer(Modifier.height(10.dp))
                            Text("Uploading…", color = Color.White.copy(alpha = 0.75f), fontSize = 13.sp)
                        }
                        preview != null -> AsyncImage(
                            model = preview,
                            contentDescription = "Story photo preview",
                            contentScale = ContentScale.Fit,
                            modifier = Modifier.fillMaxSize(),
                        )
                        else -> Text(
                            "Pick a photo to share",
                            color = Color.White.copy(alpha = 0.6f),
                            fontSize = 14.sp,
                        )
                    }
                }
                ComposerState.Mode.VIDEO -> Box(
                    Modifier.fillMaxWidth().weight(1f).clip(RoundedCornerShape(22.dp)).background(Zinc800),
                    contentAlignment = Alignment.Center,
                ) {
                    Column(horizontalAlignment = Alignment.CenterHorizontally) {
                        if (cs.uploading) {
                            CircularProgressIndicator(color = Color.White)
                            Text("Uploading video…", color = Color.White)
                        } else {
                            Text(if (cs.videoPath == null) "Choose an MP4 up to 10 MiB" else "Video uploaded and ready to post", color = Color.White)
                            androidx.compose.material3.TextButton(onClick = {
                                videoPicker.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.VideoOnly))
                            }, enabled = !cs.posting) { Text(if (cs.videoPath == null) "Choose video" else "Replace video") }
                        }
                    }
                }
            }

            Spacer(Modifier.height(10.dp))

            if(cs.mode==ComposerState.Mode.PHOTO && originalPhoto!=null){
                Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(8.dp)){
                    PhotoFilter.entries.forEach{filter->
                        FilterChip(selected=photoFilter==filter,onClick={applyFilter(filter)},enabled=!cs.uploading&&!cs.posting,label={Text(filter.label)})
                    }
                }
            }

            if(cs.mode==ComposerState.Mode.PHOTO&&cs.imagePath!=null&&originalPhoto!=null){
                Text("Sticker",color=Color.White,fontSize=12.sp)
                Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(8.dp)){
                    PhotoSticker.entries.forEach{sticker->FilterChip(selected=photoSticker==sticker,onClick={applyFilter(photoFilter,sticker)},enabled=!cs.uploading&&!cs.posting,label={Text(sticker.label)})}
                }
                if(photoSticker!=PhotoSticker.NONE){
                    val enabled=!cs.uploading&&!cs.posting
                    Column(Modifier.fillMaxWidth()){
                        Text("Sticker placement")
                        Text("Horizontal");androidx.compose.material3.Slider(value=placementDraft.x,onValueChange={placementDraft=placementDraft.copy(x=it)},enabled=enabled)
                        Text("Vertical");androidx.compose.material3.Slider(value=placementDraft.y,onValueChange={placementDraft=placementDraft.copy(y=it)},enabled=enabled)
                        Text("Size");androidx.compose.material3.Slider(value=placementDraft.size,onValueChange={placementDraft=placementDraft.copy(size=it)},valueRange=.04f.. .18f,enabled=enabled)
                        Row(horizontalArrangement=Arrangement.spacedBy(8.dp)){
                            androidx.compose.material3.OutlinedButton(onClick={placementDraft=StickerPlacement()},enabled=enabled,modifier=Modifier.weight(1f)){Text("Reset")}
                            androidx.compose.material3.Button(onClick={applyFilter(photoFilter,photoSticker,placementDraft)},enabled=enabled&&placementDraft!=placement,modifier=Modifier.weight(1f)){Text("Apply")}
                        }
                        if(placementDraft!=placement)Text("Apply to update the published photo.")
                    }
                }
            }

            Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), verticalAlignment = Alignment.CenterVertically) {
                listOf("none", "dawn", "tide", "starlight").forEach { track ->
                    FilterChip(selected = music == track, onClick = { music = track }, enabled = !cs.posting, label = { Text(track.replaceFirstChar { it.uppercase() }) })
                }
                if (!cs.posting) androidx.compose.runtime.key(music) { StoryMusicPreview(music) }
            }
            if (cs.mode == ComposerState.Mode.VIDEO) {
                VideoStoryFilterSelector(videoFilter, enabled = !cs.posting, onSelect = { videoFilter = it })
                Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), verticalAlignment = Alignment.CenterVertically) {
                    listOf("none", "star", "heart", "moon").forEach { sticker ->
                        FilterChip(selected = videoSticker == sticker, onClick = { videoSticker = sticker },
                            enabled = !cs.posting, label = { Text(sticker.replaceFirstChar { it.uppercase() }) })
                    }
                    VideoStoryStickerArtwork(videoSticker, Modifier.size(48.dp))
                }
            }
            // Caption (photo mode: optional) + live 280 counter.
            Row(verticalAlignment = Alignment.CenterVertically) {
                TextField(
                    value = cs.caption,
                    onValueChange = { if (!cs.posting) cs = cs.withCaption(it) },
                        enabled = !cs.posting,
                    placeholder = {
                        Text(
                            if (cs.mode == ComposerState.Mode.TEXT) "Type your status…" else "Add a caption (optional)…",
                            color = Color(0xFFA1A1AA),
                        )
                    },
                    textStyle = TextStyle(color = Color.White, fontSize = 15.sp),
                    colors = TextFieldDefaults.colors(
                        focusedContainerColor = Zinc800,
                        unfocusedContainerColor = Zinc800,
                        cursorColor = Color.White,
                        focusedIndicatorColor = Color.Transparent,
                        unfocusedIndicatorColor = Color.Transparent,
                    ),
                    shape = RoundedCornerShape(14.dp),
                    modifier = Modifier.weight(1f),
                )
                Spacer(Modifier.width(10.dp))
                val remaining = ComposerState.CAPTION_MAX - cs.caption.length
                Text(
                    "$remaining",
                    color = if (remaining <= 20) Rose500 else Color(0xFFA1A1AA),
                    fontSize = 12.sp,
                    fontWeight = FontWeight.SemiBold,
                    modifier = Modifier.padding(end = 4.dp),
                )
            }

            Spacer(Modifier.height(10.dp))

            // 8 gradient swatches - text-story affordance (wire: background only for text).
            if (cs.mode == ComposerState.Mode.TEXT) {
                Row(
                    Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(10.dp, Alignment.CenterHorizontally),
                ) {
                    StoryPalette.keys.forEach { key ->
                        val selected = key == cs.background
                        Box(
                            Modifier
                                .size(34.dp)
                                .clip(CircleShape)
                                .background(brush = Brush.linearGradient(StoryPalette.swatchColors(key)))
                                .border(
                                    width = if (selected) 2.5.dp else 1.dp,
                                    color = if (selected) Color.White else Color.White.copy(alpha = 0.25f),
                                    shape = CircleShape,
                                )
                                .clickable { cs = cs.withBackground(key) },
                            contentAlignment = Alignment.Center,
                        ) {}
                    }
                }
            }

            cs.error?.let { message ->
                Spacer(Modifier.height(10.dp))
                Text(
                    message,
                    color = Rose500,
                    fontSize = 13.sp,
                    modifier = Modifier
                        .fillMaxWidth()
                        .clip(RoundedCornerShape(12.dp))
                        .background(Rose500.copy(alpha = 0.10f))
                        .padding(horizontal = 12.dp, vertical = 8.dp),
                )
            }
        }
    }
}

@Composable
private fun ModePill(
    label: String,
    icon: androidx.compose.ui.graphics.vector.ImageVector,
    active: Boolean,
    onSelect: () -> Unit,
) {
    Row(
        Modifier
            .clip(RoundedCornerShape(999.dp))
            .background(if (active) Emerald600 else Color.Transparent)
            .clickable(onClick = onSelect)
            .padding(horizontal = 14.dp, vertical = 7.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Icon(icon, contentDescription = label, tint = Color.White, modifier = Modifier.size(15.dp))
        Spacer(Modifier.width(6.dp))
        Text(label, color = Color.White, fontSize = 13.sp, fontWeight = FontWeight.SemiBold)
    }
}


private suspend fun readStoryMP4(context: Context, uri: Uri): ByteArray = withContext(Dispatchers.IO) {
    val limit = 10 * 1024 * 1024
    val mime = context.contentResolver.getType(uri)
    require(mime == "video/mp4" || mime == null) { "Choose a video in MP4 format." }
    val input = context.contentResolver.openInputStream(uri) ?: error("Couldn’t open that video.")
    val output = ByteArrayOutputStream()
    val buffer = ByteArray(64 * 1024)
    input.use {
        while (true) {
            currentCoroutineContext().ensureActive()
            val count = it.read(buffer)
            if (count < 0) break
            require(output.size() + count <= limit) { "Choose an MP4 no larger than 10 MiB." }
            output.write(buffer, 0, count)
        }
    }
    require(output.size() > 0) { "The selected video is empty." }
    val checker = android.media.MediaMetadataRetriever()
    try {
        checker.setDataSource(context, uri)
        require(checker.extractMetadata(android.media.MediaMetadataRetriever.METADATA_KEY_HAS_VIDEO) == "yes") {
            "This file has no playable video track."
        }
    } finally {
        checker.release()
    }
    output.toByteArray()
}
