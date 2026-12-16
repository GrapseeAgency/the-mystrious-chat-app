package app.pulse.feature.stories

import app.pulse.ui.PulseIcons
import app.pulse.ui.LocalPulseReducedMotion
import app.pulse.ui.LocalPulseGentleMotion
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.selection.selectable
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.Shadow
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontFamily
import android.content.Context
import android.net.Uri
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas as BitmapCanvas
import android.graphics.ColorMatrix
import android.graphics.ColorMatrixColorFilter
import app.pulse.protocol.StoryVideoSticker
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
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.imePadding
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
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.focus.onFocusChanged
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.text.input.TextFieldValue
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import app.pulse.core.media.PulseMedia
import coil.compose.AsyncImage
import kotlinx.coroutines.launch
import kotlinx.coroutines.Job
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.cancelChildren

private data class RemovalTarget(val mode: ComposerState.Mode, val localId: String)
private class RemovalIntent(val target: RemovalTarget)

enum class PhotoFilter(val label:String) {
    ORIGINAL("Original"), WARM("Warm"), COOL("Cool"), MONO("Mono")
}

enum class PhotoSticker(val label:String){NONE("None"),STAR("Star"),HEART("Heart"),MOON("Moon")}

suspend fun renderStoryFilter(source:String, filter:PhotoFilter, sticker:PhotoSticker,placement:StickerPlacement):String = withContext(Dispatchers.Default) {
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
                val stamp = placement.project(result.width.toFloat(), result.height.toFloat())
                canvas.save()
                canvas.translate(stamp.x, stamp.y)
                canvas.scale(stamp.radius, stamp.radius)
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
 * Full-screen story composer (Wave 4): Text/Photo/Video modes, 280 UTF-16-unit posting
 * limit with a live caption counter, 8 gradient swatches (text mode), explicit Post
 * button (Enter inserts a newline - never send-on-Enter), local photo
 * editing and preview until Post, progress states and
 * user-visible errors. Success closes via [onPublished].
 */
@Composable
fun StoryComposerScreen(
    onPublished: () -> Unit,
    onClose: () -> Unit,
    storiesVm: StoriesViewModel,
) {
    val owner = storiesVm.storySessionKey()
    androidx.compose.runtime.key(owner) {
        OwnedStoryComposerScreen(onPublished, onClose, storiesVm)
    }
}

@Composable
private fun OwnedStoryComposerScreen(onPublished: () -> Unit, onClose: () -> Unit, storiesVm: StoriesViewModel) {
    var cs by remember { mutableStateOf(ComposerState()) }
    var captionInput by remember { mutableStateOf(TextFieldValue()) }
    var captionFocus by remember { mutableStateOf<ComposerState.Mode?>(null) }
    var captionLease by remember { mutableStateOf(Any()) }
    val focusManager = LocalFocusManager.current
    var draftPhoto by remember { mutableStateOf<StoryPhotoDraft?>(null) }
    var originalPhoto by remember { mutableStateOf<String?>(null) }
    var photoFilter by remember { mutableStateOf(PhotoFilter.ORIGINAL) }
    var photoSticker by remember { mutableStateOf(PhotoSticker.NONE) }
    var music by remember { mutableStateOf("none") }
    var videoSticker by remember { mutableStateOf("none") }
    var videoFilter by remember { mutableStateOf("original") }
    var draftVideo by remember { mutableStateOf<StoryVideoDraft?>(null) }
    var placement by remember {mutableStateOf(StickerPlacement())}
    var placementDraft by remember {mutableStateOf(StickerPlacement())}
    var photoPickerOpen by remember { mutableStateOf(false) }
    var videoPickerOpen by remember { mutableStateOf(false) }
    var removal by remember { mutableStateOf<RemovalIntent?>(null) }
    var videoPreviewEpoch by remember { mutableStateOf(0) }
    var photoJob by remember { mutableStateOf<Job?>(null) }
    val context = LocalContext.current
    val lifecycle=androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    val scope = rememberCoroutineScope()
    val phase by lifecycle.currentStateFlow.collectAsState()
    val reduced = LocalPulseReducedMotion.current
    val gentle = LocalPulseGentleMotion.current
    val gate = remember { Animatable(1f) }
    var editCue by remember { mutableStateOf(0) }
    val canAnimate = phase.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED) &&
        !cs.posting && !cs.uploading && !reduced
    var consumedCue by remember { mutableStateOf(0) }
    LaunchedEffect(editCue, canAnimate, gentle, cs.mode) {
        val shouldPlay = editCue != consumedCue && canAnimate
        consumedCue = editCue
        if (shouldPlay) {
            gate.snapTo(0f)
            gate.animateTo(1f, tween(if (gentle) 700 else 540, easing = LinearEasing))
        } else {
            gate.snapTo(1f)
        }
    }
    val previewAudio = rememberStoryAudioPrivacy()
    fun hasPendingStickerPlacement() =
        cs.mode == ComposerState.Mode.PHOTO && photoSticker != PhotoSticker.NONE && placementDraft != placement
    val session = remember { storiesVm.boundComposerSession() }
    fun activeCaption(mode: ComposerState.Mode, ticket: Any): Boolean = captionLease === ticket && cs.mode == mode &&
        session != null && storiesVm.acceptsComposer(session) && !cs.posting && !photoPickerOpen && !videoPickerOpen &&
        lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
    fun acceptCaption(mode: ComposerState.Mode, ticket: Any, value: TextFieldValue) {
        if (!activeCaption(mode, ticket)) return
        // Echo native text, selection and marked range synchronously; no clipping, normalization or cursor teleport.
        captionInput = value
        if (cs.caption != value.text) cs = cs.withEditorCaption(value.text)
    }
    fun captionFocusChanged(mode: ComposerState.Mode, ticket: Any, focused: Boolean) {
        if (captionLease !== ticket || cs.mode != mode) return
        if (focused && activeCaption(mode, ticket)) captionFocus = mode
        else if (!focused && captionFocus == mode) {
            captionFocus = null
            if (captionInput.composition != null) captionInput = captionInput.copy(composition = null)
        }
    }
    fun retireCaptionInput() {
        captionLease = Any(); captionFocus = null
        if (captionInput.composition != null) captionInput = captionInput.copy(composition = null)
    }
    fun captionSettled() = captionFocus == null && captionInput.composition == null
    val captionTicket = captionLease
    val captionOwned = session != null && storiesVm.acceptsComposer(session)
    fun canPostDraft(): Boolean =
        captionSettled() && cs.caption == captionInput.text &&
            removal == null && !photoPickerOpen && !videoPickerOpen &&
            !cs.uploading && !cs.posting && cs.captionRemaining >= 0 && when (cs.mode) {
            ComposerState.Mode.PHOTO -> draftPhoto != null && !hasPendingStickerPlacement()
            ComposerState.Mode.VIDEO -> draftVideo != null
            ComposerState.Mode.TEXT -> cs.canPost
        }
    fun mayPreviewMusic() = removal == null && !photoPickerOpen && !videoPickerOpen &&
        session != null && storiesVm.acceptsComposer(session) &&
        lifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED) && !cs.uploading && !cs.posting
    val audience = rememberStoryAudiencePrompt(session?.owner) {
        session?.let { storiesVm.storyAudience(it) } ?: Result.failure(IllegalStateException("Sign in first."))
    }
    val canPositionVideoSticker = audience.reviewed?.videoStickerPlacementVersion == 1
    val stickerReady = cs.mode != ComposerState.Mode.VIDEO || ':' !in videoSticker || canPositionVideoSticker
    val musicChoices = storySoundtrackChoices(audience.reviewed?.musicCatalogVersion)
    val soundtrackAvailable = music in musicChoices
    var canPickVideo by remember { mutableStateOf(false) }
    androidx.compose.runtime.LaunchedEffect(session) {
        if (session != null) canPickVideo = storiesVm.supportsVideoStories(session)
    }

    fun activeRemovalTarget(): RemovalTarget? {
        if (session == null || !storiesVm.acceptsComposer(session) || !lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) ||
            cs.uploading || cs.posting || photoPickerOpen || videoPickerOpen) return null
        return when (cs.mode) {
            ComposerState.Mode.PHOTO -> draftPhoto?.let { RemovalTarget(cs.mode, it.localId) }
            ComposerState.Mode.VIDEO -> draftVideo?.let { RemovalTarget(cs.mode, it.localId) }
            ComposerState.Mode.TEXT -> null
        }
    }
    val visibleTarget = if (phase.isAtLeast(Lifecycle.State.RESUMED)) activeRemovalTarget() else null
    LaunchedEffect(visibleTarget) { if (removal?.target != visibleTarget) removal = null }
    DisposableEffect(lifecycle) {
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE || event == Lifecycle.Event.ON_STOP) {
                removal = null
                if (event == Lifecycle.Event.ON_PAUSE) { videoPreviewEpoch++; focusManager.clearFocus(); retireCaptionInput() }
            }
        }
        lifecycle.addObserver(observer)
        onDispose { retireCaptionInput(); lifecycle.removeObserver(observer) }
    }
    fun discardLocalMedia(intent: RemovalIntent) {
        val target = intent.target
        if (removal !== intent || activeRemovalTarget() != target) return
        previewAudio.stopPreview()
        photoJob?.cancel(); photoJob = null
        when (target.mode) {
            ComposerState.Mode.PHOTO -> {
                draftPhoto = null; originalPhoto = null
                photoFilter = PhotoFilter.ORIGINAL; photoSticker = PhotoSticker.NONE
                placement = StickerPlacement(); placementDraft = placement
                cs = cs.copy(imagePath = null, error = null)
            }
            ComposerState.Mode.VIDEO -> {
                draftVideo = null; videoFilter = "original"; videoSticker = "none"
                cs = cs.copy(videoPath = null, error = null)
            }
            ComposerState.Mode.TEXT -> return
        }
        removal = null
    }

    val photoPicker = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { uri ->
        val fromThisComposer = photoPickerOpen
        photoPickerOpen = false
        if (fromThisComposer && uri != null && !cs.posting && cs.mode == ComposerState.Mode.PHOTO && session != null && storiesVm.acceptsComposer(session)) {
            previewAudio.stopPreview()
            photoJob?.cancel()
            cs = cs.withUploading(true)
            photoJob = scope.launch {
                try {
                    val dataUrl = StoryMedia.imageToDataUrl(context, uri).getOrThrow()
                    currentCoroutineContext().ensureActive()
                    if(!storiesVm.acceptsComposer(session)||cs.mode!=ComposerState.Mode.PHOTO)return@launch
                    draftPhoto=StoryPhotoDraft.prepare(dataUrl,draftPhoto)
                    originalPhoto = dataUrl
                    photoFilter = PhotoFilter.ORIGINAL
                    photoSticker = PhotoSticker.NONE
                    placement=StickerPlacement();placementDraft=placement
                    cs = cs.copy(imagePath=null,mode=ComposerState.Mode.PHOTO).withUploading(false)
                    editCue++
                } catch (cancelled: CancellationException) { throw cancelled
                } catch (failure: Exception) {
                    if (storiesVm.acceptsComposer(session)) cs = cs.withUploading(false)
                        .withError(failure.message ?: "Couldn't prepare that photo. Any previous photo is kept.")
                }
            }
        }
    }

    fun choosePhoto() {
        if (!captionSettled() || removal != null || photoPickerOpen || videoPickerOpen || session == null || !storiesVm.acceptsComposer(session) ||
            !lifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)) return
        retireCaptionInput()
        photoPickerOpen = true
        try {
            photoPicker.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly))
        } catch (_: android.content.ActivityNotFoundException) {
            photoPickerOpen = false
            cs = cs.withError(context.getString(R.string.story_photo_picker_unavailable))
        }
    }

    val videoPicker = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { uri ->
        val fromThisComposer = videoPickerOpen
        videoPickerOpen = false
        if (fromThisComposer && uri != null && !cs.posting && cs.mode == ComposerState.Mode.VIDEO && session != null && canPickVideo && storiesVm.acceptsComposer(session)) {
            previewAudio.stopPreview()
            photoJob?.cancel()
            cs = cs.withUploading(true)
            photoJob = scope.launch {
                try {
                    val bytes = readStoryMP4(context, uri)
                    currentCoroutineContext().ensureActive()
                    if(storiesVm.acceptsComposer(session)&&cs.mode==ComposerState.Mode.VIDEO){
                        draftVideo=StoryVideoDraft(bytes)
                        cs=cs.copy(videoPath=null).withUploading(false)
                        editCue++
                    }
                } catch (cancelled: CancellationException) { throw cancelled }
                catch (failure: Exception) {
                    if (storiesVm.acceptsComposer(session) && cs.mode == ComposerState.Mode.VIDEO) {
                        cs = cs.withUploading(false).withError(failure.message ?: "Couldn’t prepare that video.")
                    }
                }
            }
        }
    }

    fun chooseVideo() {
        if (!captionSettled() || removal != null || photoPickerOpen || videoPickerOpen || session == null || !storiesVm.acceptsComposer(session) ||
            !canPickVideo || cs.mode != ComposerState.Mode.VIDEO || cs.posting || cs.uploading ||
            !lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) return
        retireCaptionInput()
        videoPickerOpen = true
        previewAudio.stopPreview()
        try {
            videoPicker.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.VideoOnly))
        } catch (_: android.content.ActivityNotFoundException) {
            videoPickerOpen = false
            cs = cs.withError(context.getString(R.string.story_video_picker_unavailable))
        }
    }

    fun applyFilter(next:PhotoFilter,sticker:PhotoSticker=photoSticker,requested:StickerPlacement?=null){
        val original=originalPhoto ?: return
        val renderedPlacement = requested ?: placement
        if(removal!=null||session==null||!storiesVm.acceptsComposer(session)||cs.mode!=ComposerState.Mode.PHOTO||cs.posting||cs.uploading||
            (next==photoFilter&&sticker==photoSticker&&renderedPlacement==placement))return
        previewAudio.stopPreview()
        photoJob?.cancel()
        cs=cs.withUploading(true)
        photoJob=scope.launch {
            try{
                val rendered=renderStoryFilter(original,next,sticker,renderedPlacement)
                currentCoroutineContext().ensureActive()
                if(!storiesVm.acceptsComposer(session)||cs.mode!=ComposerState.Mode.PHOTO||originalPhoto!=original)return@launch
                draftPhoto=StoryPhotoDraft.prepare(rendered,draftPhoto)
                photoFilter=next
                photoSticker=sticker
                placement = renderedPlacement
                if (requested != null || sticker == PhotoSticker.NONE) placementDraft = renderedPlacement
                cs=cs.copy(imagePath=null,mode=ComposerState.Mode.PHOTO,error=null).withUploading(false)
                editCue++
            }catch(cancelled:CancellationException){throw cancelled}
            catch(failure:Exception){
                if(storiesVm.acceptsComposer(session))cs=cs.withUploading(false).withError("Couldn't apply that filter. Your previous photo is kept.")
            }
        }
    }

    fun post() {
        if(!canPostDraft()||!stickerReady||session==null||!storiesVm.acceptsComposer(session)||!audience.canPost||music !in storySoundtrackChoices(audience.reviewed?.musicCatalogVersion)||!lifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED))return
        val reviewed = audience.reviewed
        val submitted = cs
        val selectedPhoto=draftPhoto.takeIf{submitted.mode==ComposerState.Mode.PHOTO}
        val selectedVideo=draftVideo.takeIf{submitted.mode==ComposerState.Mode.VIDEO}
        val selectedMusic = music
        val selectedSticker = if (submitted.mode == ComposerState.Mode.VIDEO) videoSticker else "none"
        val selectedFilter = if (submitted.mode == ComposerState.Mode.VIDEO) videoFilter else "original"
        previewAudio.stopPreview()
        cs = cs.withPosting(true)
        scope.launch {
            try {
                if(!storiesVm.acceptsComposer(session)||!lifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED))return@launch
                val photoPath=selectedPhoto?.upload{data,key->storiesVm.uploadStoryImage(data,key,session)}
                val videoPath=selectedVideo?.upload{data,key->storiesVm.uploadStoryVideo(data,key,session)}
                currentCoroutineContext().ensureActive()
                if(!storiesVm.acceptsComposer(session))return@launch
                if(!lifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)||!audience.canPost||audience.reviewed!=reviewed){
                    cs=cs.withPosting(false).withError("Review the audience and tap Post again.")
                    return@launch
                }
                storiesVm.publishStory(submitted.caption,
                    if (submitted.mode == ComposerState.Mode.TEXT) submitted.background else null,
                    photoPath, session, selectedMusic,
                    videoPath, selectedSticker, selectedFilter, reviewed).getOrThrow()
                currentCoroutineContext().ensureActive()
                if (storiesVm.acceptsComposer(session)) onPublished()
            } catch (cancelled: CancellationException) { throw cancelled
            } catch (failure: Exception) {
                if (storiesVm.acceptsComposer(session)) {
                    if (failure is app.pulse.domain.model.StoryUploadExpired) {
                        selectedPhoto?.takeIf { it === draftPhoto }?.renewExpiredUpload()
                        selectedVideo?.takeIf { it === draftVideo }?.renewExpiredUpload()
                    }
                    if (reviewed != null && failure.message?.contains("audience changed", ignoreCase = true) == true) audience.refresh()
                    cs = cs.withPosting(false).withError(failure.message ?: "Could not post your status")
                }
            }finally{if(storiesVm.acceptsComposer(session))cs=cs.withPosting(false)}
        }
    }

    BoxWithConstraints(Modifier.fillMaxSize().background(Color(0xFF09090B))) {
        val stageHeight = (maxHeight * .43f).coerceIn(216.dp, 340.dp)
        Column(
            Modifier
                .fillMaxSize()
                .statusBarsPadding()
                .navigationBarsPadding()
                .imePadding()
                .padding(14.dp),
        ) {
            // Header: close + title + explicit Post.
            Row(verticalAlignment = Alignment.CenterVertically) {
                Box(
                    Modifier
                        .size(38.dp)
                        .clip(CircleShape)
                        .background(Zinc800)
                        .clickable { previewAudio.stopPreview(); scope.coroutineContext.cancelChildren(); onClose() },
                    contentAlignment = Alignment.Center,
                ) {
                    Icon(PulseIcons.X, contentDescription = "Close composer", tint = Color.White, modifier = Modifier.size(20.dp))
                }
                Spacer(Modifier.width(10.dp))
                Text(
                    "New status",
                    color = Color.White,
                    fontSize = 20.sp,
                    fontFamily = FontFamily.Serif,
                    fontWeight = FontWeight.SemiBold,
                    modifier = Modifier.weight(1f),
                )
                val finishingCaption = captionFocus != null
                Button(
                    onClick = {
                        if (captionLease !== captionTicket) return@Button
                        if (finishingCaption) {
                            if (captionFocus != null && captionLease === captionTicket) focusManager.clearFocus()
                        } else if (captionFocus == null) post()
                    },
                    enabled = if (finishingCaption) captionOwned && phase.isAtLeast(Lifecycle.State.RESUMED)
                        else canPostDraft() && captionOwned && audience.canPost && soundtrackAvailable && stickerReady,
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
                    Text(if (finishingCaption) stringResource(R.string.story_caption_finish) else "Post",
                        fontSize = 14.sp, fontWeight = FontWeight.Bold)
                }
            }

            Column(Modifier.weight(1f).verticalScroll(rememberScrollState()).padding(bottom = 6.dp)) {
                StoryAudiencePrompt(audience, enabled = !cs.posting)

                // Text / Photo pill toggle.
                Spacer(Modifier.height(12.dp))
                Row(
                    Modifier
                        .clip(RoundedCornerShape(999.dp))
                        .background(Zinc800)
                        .horizontalScroll(rememberScrollState())
                        .padding(4.dp),
                ) {
                    ModePill("Text", PulseIcons.Pencil, cs.mode == ComposerState.Mode.TEXT, enabled = !cs.posting && captionSettled()) {
                        if (!cs.posting && captionSettled() && cs.mode != ComposerState.Mode.TEXT) {
                            focusManager.clearFocus(); retireCaptionInput()
                            removal = null
                            previewAudio.stopPreview()
                            photoJob?.cancel()
                            cs = cs.withUploading(false).withMode(ComposerState.Mode.TEXT)
                        }
                    }
                    ModePill("Photo", PulseIcons.Camera, cs.mode == ComposerState.Mode.PHOTO, enabled = !cs.posting && captionSettled()) {
                        if (!cs.posting && captionSettled() && cs.mode != ComposerState.Mode.PHOTO) {
                            focusManager.clearFocus(); retireCaptionInput()
                            removal = null
                            previewAudio.stopPreview()
                            photoJob?.cancel()
                            cs = cs.withUploading(false).withMode(ComposerState.Mode.PHOTO)
                            if (draftPhoto == null) choosePhoto()
                        }
                    }
                    if (canPickVideo) {
                        ModePill("Video", PulseIcons.Camera, cs.mode == ComposerState.Mode.VIDEO, enabled = !cs.posting && captionSettled()) {
                            if (!cs.posting && captionSettled() && cs.mode != ComposerState.Mode.VIDEO) {
                                focusManager.clearFocus(); retireCaptionInput()
                                removal = null
                                previewAudio.stopPreview()
                                photoJob?.cancel()
                                cs = cs.withUploading(false).withMode(ComposerState.Mode.VIDEO)
                                if (draftVideo == null) chooseVideo()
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
                            .height(stageHeight)
                            .clip(RoundedCornerShape(22.dp))
                            .background(brush = StoryPalette.gradient(cs.background)),
                        contentAlignment = Alignment.Center,
                    ) {
                        StoryEditorialGate(gate, canAnimate, gentle, Modifier.matchParentSize())
                        TextField(
                            value = if (captionOwned) captionInput else TextFieldValue(),
                            onValueChange = { acceptCaption(ComposerState.Mode.TEXT, captionTicket, it) },
                            enabled = activeCaption(ComposerState.Mode.TEXT, captionTicket), maxLines = 7,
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
                                shadow = Shadow(Color.Black.copy(alpha = .70f), Offset(0f, 1.5f), 5f),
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
                                .padding(horizontal = 26.dp, vertical = 14.dp)
                                .onFocusChanged { captionFocusChanged(ComposerState.Mode.TEXT, captionTicket, it.isFocused) },
                        )
                    }

                    ComposerState.Mode.PHOTO -> Box(
                        Modifier
                            .fillMaxWidth()
                            .height(stageHeight)
                            .clip(RoundedCornerShape(22.dp))
                            .background(Zinc800),
                        contentAlignment = Alignment.Center,
                    ) {
                        val preview = draftPhoto?.preview
                        when {
                            cs.uploading && preview == null -> Column(horizontalAlignment = Alignment.CenterHorizontally) {
                                CircularProgressIndicator(color = Color.White.copy(alpha = 0.7f))
                                Spacer(Modifier.height(10.dp))
                                Text("Preparing photo…", color = Color.White.copy(alpha = 0.75f), fontSize = 13.sp)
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
                        StoryEditorialGate(gate, canAnimate, gentle, Modifier.matchParentSize())
                        if (preview != null && cs.uploading) {
                            CircularProgressIndicator(Modifier.align(Alignment.TopEnd).padding(12.dp).size(24.dp), strokeWidth = 2.dp)
                        }
                        if (!cs.uploading && !cs.posting && removal == null) {
                            androidx.compose.material3.FilledTonalButton(
                                onClick = {
                                    if (!cs.uploading && !cs.posting && cs.mode == ComposerState.Mode.PHOTO &&
                                        session != null && storiesVm.acceptsComposer(session)) {
                                        previewAudio.stopPreview()
                                        choosePhoto()
                                    }
                                },
                                enabled = captionSettled(),
                                modifier = Modifier.align(Alignment.BottomCenter).padding(10.dp),
                            ) { Text(if (preview == null) "Choose photo" else "Replace photo") }
                        }
                    }
                    ComposerState.Mode.VIDEO -> Box(
                        Modifier.fillMaxWidth().height(stageHeight).clip(RoundedCornerShape(22.dp)).background(Zinc800),
                        contentAlignment = Alignment.Center,
                    ) {
                        Column(horizontalAlignment = Alignment.CenterHorizontally) {
                            if (cs.uploading) {
                                CircularProgressIndicator(color = Color.White)
                                Text("Preparing video…", color = Color.White)
                            } else {
                                val selectedPath = draftVideo?.localId
                                val selectedBytes = draftVideo?.bytes
                                if (selectedPath != null && selectedBytes != null && session != null) {
                                    if (removal == null && !videoPickerOpen && phase.isAtLeast(Lifecycle.State.RESUMED)) {
                                        androidx.compose.runtime.key(videoPreviewEpoch, selectedPath) {
                                            StoryComposerVideoPreview(selectedPath, selectedBytes, videoFilter, videoSticker,
                                                enabled = !cs.posting, owns = {
                                                    removal == null && !videoPickerOpen && draftVideo?.localId == selectedPath &&
                                                        cs.mode == ComposerState.Mode.VIDEO && !cs.posting && !cs.uploading &&
                                                        lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) && storiesVm.acceptsComposer(session)
                                                }, modifier = Modifier.fillMaxWidth().weight(1f))
                                        }
                                    } else {
                                        Text(androidx.compose.ui.res.stringResource(R.string.story_local_video_selected), color = Color.White)
                                    }
                                } else {
                                    Text(if (selectedPath == null) "Choose an MP4 up to 10 MiB" else "Choose video again to preview",
                                        color = Color.White)
                                }
                                if (removal == null) {
                                    androidx.compose.material3.TextButton(onClick = ::chooseVideo, enabled = !cs.posting && !videoPickerOpen && captionSettled()) {
                                        Text(if (draftVideo == null) "Choose video" else "Replace video")
                                    }
                                }
                            }
                        }
                        StoryEditorialGate(gate, canAnimate, gentle, Modifier.matchParentSize())
                    }
                }

                Spacer(Modifier.height(10.dp))

                if (visibleTarget != null) {
                    val intent = removal?.takeIf { it.target == visibleTarget }
                    StoryDraftRemovalControls(photo = visibleTarget.mode == ComposerState.Mode.PHOTO, reviewing = intent != null,
                        onReview = {
                            if (removal == null && activeRemovalTarget() == visibleTarget) {
                                previewAudio.stopPreview()
                                removal = RemovalIntent(visibleTarget)
                            }
                        },
                        onKeep = { if (intent != null && removal === intent) removal = null },
                        onRemove = { if (intent != null) discardLocalMedia(intent) })
                }
                if(removal==null && cs.mode==ComposerState.Mode.PHOTO && originalPhoto!=null){
                    Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(8.dp)){
                        PhotoFilter.entries.forEach{filter->
                            FilterChip(selected=photoFilter==filter,onClick={applyFilter(filter)},enabled=!cs.uploading&&!cs.posting,label={Text(filter.label)})
                        }
                    }
                }

                if(removal==null && cs.mode==ComposerState.Mode.PHOTO&&draftPhoto!=null&&originalPhoto!=null){
                    Text("Sticker",color=Color.White,fontSize=12.sp)
                    Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(8.dp)){
                        PhotoSticker.entries.forEach{sticker->FilterChip(selected=photoSticker==sticker,onClick={applyFilter(photoFilter,sticker)},enabled=!cs.uploading&&!cs.posting,label={Text(sticker.label)})}
                    }
                    val source = originalPhoto
                    val draft = draftPhoto
                    val sticker = photoSticker
                    val filter = photoFilter
                    if (source != null && draft != null && session != null && sticker != PhotoSticker.NONE) {
                        fun mayPlace(): Boolean = removal == null && storiesVm.acceptsComposer(session) && draftPhoto === draft &&
                            originalPhoto === source && photoSticker == sticker && photoFilter == filter &&
                            cs.mode == ComposerState.Mode.PHOTO && !cs.uploading && !cs.posting && !photoPickerOpen &&
                            lifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)
                        fun edit(change: (StickerPlacement) -> StickerPlacement) {
                            if (mayPlace()) placementDraft = change(placementDraft)
                        }
                        val enabled = phase.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED) && mayPlace()
                        Column(Modifier.fillMaxWidth()) {
                            Text("Sticker placement", color = Color.White,
                                modifier = Modifier.semantics { heading() })
                            StoryStickerPlacementEditor(source, filter, sticker, placementDraft, enabled) { next ->
                                edit { it.copy(x = next.x, y = next.y) }
                            }
                            androidx.compose.runtime.key(draft, filter, sticker) {
                                StoryStickerPrecisionControls(placementDraft, enabled, ::edit)
                            }
                            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                androidx.compose.material3.OutlinedButton(onClick = { edit { StickerPlacement() } },
                                    enabled = enabled, modifier = Modifier.weight(1f)) { Text("Reset") }
                                Button(onClick = { if (mayPlace()) applyFilter(filter, sticker, placementDraft) },
                                    enabled = enabled && hasPendingStickerPlacement(), modifier = Modifier.weight(1f)) { Text("Apply") }
                            }
                            if (hasPendingStickerPlacement()) {
                                Text("Apply or undo your placement changes before posting.", color = Color.White)
                                androidx.compose.material3.TextButton(onClick = { edit { placement } }, enabled = enabled) { Text("Undo changes") }
                            }
                        }
                    }
                }

                if (!soundtrackAvailable) Text("Refresh the Story audience or choose another track.", style = MaterialTheme.typography.bodySmall)
                Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), verticalAlignment = Alignment.CenterVertically) {
                    musicChoices.forEach { track ->
                        FilterChip(selected = music == track, onClick = {
                            if (music != track) { previewAudio.stopPreview(); music = track }
                        }, enabled = mayPreviewMusic(), label = { Text(if (track == "none") "No music" else track.replaceFirstChar { it.uppercase() }) })
                    }
                }
                if (mayPreviewMusic() && !photoPickerOpen && soundtrackAvailable) {
                    val selected = music
                    val mode = cs.mode
                    val photo = draftPhoto
                    val video = draftVideo
                    androidx.compose.runtime.key(selected, mode, photo, video) {
                        StoryMusicPreview(selected, audioPrivacy = previewAudio, draftPlaybackAllowed = {
                            mayPreviewMusic() && !photoPickerOpen && music == selected && cs.mode == mode &&
                                draftPhoto === photo && draftVideo === video &&
                                selected in storySoundtrackChoices(audience.reviewed?.musicCatalogVersion)
                        })
                    }
                }
                if (removal == null && cs.mode == ComposerState.Mode.VIDEO) {
                    if (draftVideo != null) Text("Video preview is muted. Preview the soundtrack separately.", style = MaterialTheme.typography.bodySmall)
                    VideoStoryFilterSelector(videoFilter, enabled = !cs.posting, onSelect = { if (videoFilter != it) { videoFilter = it; editCue++ } })
                    Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), verticalAlignment = Alignment.CenterVertically) {
                        listOf("none", "star", "heart", "moon").forEach { sticker ->
                            FilterChip(selected = StoryVideoSticker.design(videoSticker) == sticker, onClick = {
                                val next = StoryVideoSticker.style(sticker, StoryVideoSticker.placement(videoSticker))
                                if (videoSticker != next) { videoSticker = next; editCue++ }
                            },
                                enabled = !cs.posting, label = { Text(sticker.replaceFirstChar { it.uppercase() }) })
                        }
                        VideoStoryStickerArtwork(StoryVideoSticker.design(videoSticker), Modifier.size(48.dp))
                    }
                    StoryVideoStickerPositions(videoSticker, canPositionVideoSticker, !cs.posting) { choice ->
                        if (videoSticker != choice) { videoSticker = choice; editCue++ }
                    }
                }
                // The same authored caption follows all three modes; the remaining budget is in UTF-16 units.
                val captionMode = cs.mode
                val remaining = if (captionOwned) cs.captionRemaining else ComposerState.CAPTION_MAX
                Row(verticalAlignment = Alignment.CenterVertically) {
                    if (cs.mode == ComposerState.Mode.TEXT) {
                        Spacer(Modifier.weight(1f))
                    } else {
                        TextField(
                            value = if (captionOwned) captionInput else TextFieldValue(),
                            onValueChange = { acceptCaption(captionMode, captionTicket, it) },
                            enabled = activeCaption(captionMode, captionTicket), maxLines = 5,
                            placeholder = {
                                Text(
                                    "Add a caption (optional)…",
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
                            modifier = Modifier.weight(1f).onFocusChanged { captionFocusChanged(captionMode, captionTicket, it.isFocused) },
                        )
                        Spacer(Modifier.width(10.dp))
                    }
                    val budgetLabel = stringResource(if (remaining >= 0) R.string.story_caption_remaining else R.string.story_caption_over,
                        kotlin.math.abs(remaining))
                    Text(
                        if (remaining >= 0) remaining.toString() else "+${-remaining}",
                        color = if (remaining <= 20) Rose500 else Color(0xFFA1A1AA), fontSize = 12.sp,
                        fontWeight = FontWeight.SemiBold,
                        modifier = Modifier.padding(end = 4.dp).semantics { contentDescription = budgetLabel },
                    )
                }
                if (remaining < 0) {
                    Text(stringResource(R.string.story_caption_shorten), color = Color.White,
                        style = MaterialTheme.typography.bodySmall,
                        modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite })
                }

                Spacer(Modifier.height(10.dp))

                // 8 gradient swatches - text-story affordance (wire: background only for text).
                if (cs.mode == ComposerState.Mode.TEXT) {
                    Row(
                        Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),
                        horizontalArrangement = Arrangement.spacedBy(4.dp, Alignment.CenterHorizontally),
                    ) {
                        StoryPalette.keys.forEach { key ->
                            val selected = key == cs.background
                            Box(
                                Modifier.size(48.dp)
                                    .clip(CircleShape)
                                    .selectable(selected = selected, enabled = !cs.posting, role = Role.RadioButton) {
                                        if (!selected) { cs = cs.withBackground(key); editCue++ }
                                    }
                                    .semantics { contentDescription = "Background ${key.replaceFirstChar { it.uppercase() }}" },
                                contentAlignment = Alignment.Center,
                            ) {
                                Box(
                                    Modifier.size(34.dp).clip(CircleShape)
                                        .background(brush = Brush.linearGradient(StoryPalette.swatchColors(key)))
                                        .border(
                                            width = if (selected) 2.5.dp else 1.dp,
                                            color = Color.White.copy(alpha = if (selected) 1f else .36f),
                                            shape = CircleShape,
                                        ),
                                )
                            }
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
}

@Composable
private fun StoryEditorialGate(timeline: Animatable<Float, *>, animated: Boolean, gentle: Boolean, modifier: Modifier) {
    Canvas(modifier) {
        val inset = 13.dp.toPx()
        val horizontal = 17.dp.toPx()
        val vertical = 13.dp.toPx()
        if (size.width < 2 * (inset + horizontal) || size.height < 2 * (inset + vertical)) return@Canvas
        val progress = if (animated) timeline.value else 1f
        val strike = (kotlin.math.sin(progress * Math.PI).toFloat()).coerceAtLeast(0f)
        val brass = Color(0xFFF4D6AB)
        for (side in 0..3) {
            val sx = if (side % 2 == 0) 1f else -1f
            val sy = if (side < 2) 1f else -1f
            val x = if (sx > 0) inset else size.width - inset
            val y = if (sy > 0) inset else size.height - inset
            val corner = Path().apply {
                moveTo(x, y + sy * vertical)
                lineTo(x, y + sy * 4.dp.toPx())
                quadraticBezierTo(x, y, x + sx * 4.dp.toPx(), y)
                lineTo(x + sx * horizontal, y)
            }
            drawPath(corner, Color.Black.copy(alpha = .58f), style = Stroke(2.5.dp.toPx()))
            drawPath(corner, brass.copy(alpha = .49f + strike * (if (gentle) .13f else .34f)), style = Stroke(1.dp.toPx()))
        }
        if (!gentle && strike > .01f) {
            val end = size.width - inset - horizontal
            val start = inset + horizontal
            val x = start + (end - start) * progress
            val y = inset
            val length = 30.dp.toPx()
            val tail = (x - length).coerceAtLeast(start)
            if (x > tail + .5f) drawLine(
                Brush.horizontalGradient(listOf(Color.Transparent, brass.copy(alpha = strike * .85f)), tail, x),
                Offset(tail, y), Offset(x, y), strokeWidth = 1.dp.toPx(),
            )
        }
    }
}

@Composable
private fun ModePill(
    label: String,
    icon: androidx.compose.ui.graphics.vector.ImageVector,
    active: Boolean,
    enabled: Boolean,
    onSelect: () -> Unit,
) {
    Row(
        Modifier
            .clip(RoundedCornerShape(999.dp))
            .background(if (active) Emerald600 else Color.Transparent)
            .clickable(enabled = enabled, onClick = onSelect)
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
    val bytes = stripStoryMP4UserMetadata(output.toByteArray())
    val checker = android.media.MediaMetadataRetriever()
    val exactBytes = object : android.media.MediaDataSource() {
        override fun getSize(): Long = bytes.size.toLong()
        override fun close() = Unit
        override fun readAt(position: Long, buffer: ByteArray, offset: Int, size: Int): Int {
            if (size == 0) return 0
            if (position < 0 || position >= bytes.size.toLong()) return -1
            val start = position.toInt()
            val count = minOf(size, bytes.size - start)
            bytes.copyInto(buffer, offset, start, start + count)
            return count
        }
    }
    try {
        checker.setDataSource(exactBytes)
        require(checker.extractMetadata(android.media.MediaMetadataRetriever.METADATA_KEY_HAS_VIDEO) == "yes") {
            "This file has no playable video track."
        }
    } finally {
        checker.release()
    }
    bytes
}
