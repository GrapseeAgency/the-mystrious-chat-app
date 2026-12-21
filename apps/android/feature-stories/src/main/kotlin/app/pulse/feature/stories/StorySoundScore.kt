package app.pulse.feature.stories

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.FilterChip
import androidx.compose.material3.FilterChipDefaults
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.withTransform
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import app.pulse.ui.pulseAuthoredChromeDp
import kotlin.math.PI
import kotlin.math.ln
import kotlin.math.roundToInt
import kotlin.math.sin

/** Source motif used by both the PCM synth and its silent score. This is authored dynamics, not a microphone or meter. */
internal class StoryMotif private constructor(val pitches: DoubleArray, val pace: Double = 1.0, val overtone: Boolean = false) {
    fun envelope(t: Double) = minOf(1.0, t / .6, (5.0 - t) / .8).coerceAtLeast(0.0)
    fun voiceWeight(n: Int, t: Double) = .5 + .5 * sin(2 * PI * (.18 + n * .07) * t * pace)
    fun midi(n: Int) = (69 + 12 * ln(pitches[n] / 440.0) / ln(2.0)).roundToInt()
    fun name(n: Int): String {
        val note = midi(n)
        return "${pitchNames[note % 12]}${note / 12 - 1}"
    }
    fun names() = pitches.indices.joinToString(" · ") { name(it) }
    fun strongest(t: Double) = name(pitches.indices.maxBy { voiceWeight(it,t) })

    companion object {
        private val pitchNames = listOf("C", "C♯", "D", "D♯", "E", "F", "F♯", "G", "G♯", "A", "A♯", "B")
        private val catalog = mapOf(
            "dawn" to StoryMotif(doubleArrayOf(130.8128,164.8138,195.9977,261.6256)),
            "tide" to StoryMotif(doubleArrayOf(110.0,146.8324,164.8138,220.0)),
            "starlight" to StoryMotif(doubleArrayOf(146.8324,185.0,220.0,293.6648)),
            "rainlight" to StoryMotif(doubleArrayOf(174.6141,261.6256,293.6648,349.2282),1.30),
            "emberwood" to StoryMotif(doubleArrayOf(98.0,146.8324,196.0,246.9417),.65,true)
        )
        fun named(id: String?) = catalog[id]
    }
}

private data class ScoreRibbon(val y: Float, val body: Path, val crest: Path)

/** 280 × 68 engraving, shared with the iOS plate and independent of display scale/reading direction. */
private fun StoryMotif.ribbons(): List<ScoreRibbon> = pitches.indices.map { n ->
    val y = 57f - (midi(n) - 43) * 2.13f
    val upper = Path()
    val shape = Path()
    fun radius(i: Int): Float {
        val t = i / 16.0
        return (2.24 * envelope(t) * voiceWeight(n, t)).toFloat()
    }
    for (i in 0..80) {
        val x = 12f + i * 3.2f
        val top = y - radius(i)
        if (i == 0) { upper.moveTo(x,top); shape.moveTo(x,top) }
        else { upper.lineTo(x,top); shape.lineTo(x,top) }
    }
    for (i in 80 downTo 0) shape.lineTo(12f + i * 3.2f, y + radius(i))
    shape.close()
    ScoreRibbon(y,shape,upper)
}

private fun DrawScope.readHead(motif: StoryMotif, ribbons: List<ScoreRibbon>, time: Float, bright: Boolean) {
    val x = 12f + 256f * (time / 5f).coerceIn(0f,1f)
    val color = if (bright) Color(0xFFFFDAA3) else Color(0xFFE8B98A)
    drawLine(Color(0xFF0C141A),Offset(x-1f,6f),Offset(x-1f,62f),1.7f)
    drawLine(color,Offset(x,6f),Offset(x,62f),.85f)
    // Each contact catches its own voice crest; the tail length is the authored gain at this instant.
    val contact = if (bright) Color(0xFFFFE7BB) else Color(0xFFB9CEBF)
    ribbons.forEachIndexed { n, ribbon ->
        val gain = (motif.envelope(time.toDouble()) * motif.voiceWeight(n,time.toDouble())).toFloat()
        val y = ribbon.y - 2.24f * gain
        val end = maxOf(12f, x - 1.4f)
        drawLine(contact,Offset(maxOf(12f,end - 1.4f - 6f*gain),y),Offset(end,y),.6f + .5f*gain)
        drawCircle(contact,.6f + .5f*gain,Offset(x,y))
    }
    val pin = Path().apply { moveTo(x-2.8f,3f); lineTo(x+2.8f,3f); lineTo(x,7f); close() }
    drawPath(pin,color)
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
internal fun StoryScoreControl(motif: StoryMotif, start: Int, readAt: Float, sounding: Boolean, enabled: Boolean,
                               choose: (Int) -> Unit) {
    val voices = remember(motif) { motif.ribbons() }
    val notes = remember(motif) { motif.names() }
    val pitchLabel = stringResource(R.string.story_score_pitches, notes.replace("♯", " sharp "))
    val ink = Color(0xFFEEF0EA)
    // The composer can mount this as an item in an unbounded horizontal rail.
    // Cap the plate before fillMaxWidth so the drawing still gets a real width.
    Column(Modifier.widthIn(max = pulseAuthoredChromeDp(304f)).fillMaxWidth()
        .background(Color(0xFF152029), RoundedCornerShape(pulseAuthoredChromeDp(12f)))
        .padding(pulseAuthoredChromeDp(12f))) {
        Text(stringResource(R.string.story_score_title),color = ink)
        Text(notes,color = Color(0xFFB8CEC7), modifier = Modifier.clearAndSetSemantics { contentDescription = pitchLabel })
        BoxWithConstraints(Modifier.fillMaxWidth()) {
            // A narrow sheet reduces both axes equally; display zoom doesn't stretch the artwork.
            Canvas(Modifier.fillMaxWidth().height(maxWidth * (68f / 280f)).clearAndSetSemantics { }) {
                withTransform({ scale(size.width/280f,size.height/68f, Offset.Zero) }) {
                    for (i in 0..10) {
                        val x = 12f + i*25.6f
                        drawLine(Color(0xFF45545A),Offset(x,62f),Offset(x,if(i%2==0) 65.5f else 63.7f),.8f)
                    }
                    for (voice in voices) {
                        drawLine(Color(0xFF455B60),Offset(12f,voice.y),Offset(268f,voice.y),.55f)
                        drawPath(voice.body,Color(0xFF86A8A1))
                        drawPath(voice.crest,Color(0xFFE0D8B6),style = Stroke(.7f))
                    }
                    readHead(motif,voices,readAt,sounding)
                }
            }
        }
        val cueReading = if (start == 0) stringResource(R.string.story_score_entry)
            else stringResource(R.string.story_score_dominant, start, motif.strongest(start.toDouble()).replace("♯"," sharp "))
        Text(cueReading, color = Color(0xFFB8CEC7), style = androidx.compose.material3.MaterialTheme.typography.bodySmall)
        Text(stringResource(R.string.story_score_preview_only),color = ink)
        val cueGap = pulseAuthoredChromeDp(8f)
        FlowRow(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(cueGap),
            verticalArrangement = Arrangement.spacedBy(cueGap)) {
            listOf(0,2,4).forEach { cue ->
                val label = stringResource(R.string.story_score_cue_label, cue)
                FilterChip(selected = cue == start, enabled = enabled, onClick = { choose(cue) },
                    colors = FilterChipDefaults.filterChipColors(labelColor = ink, selectedContainerColor = Color(0xFFE8B98A),
                        selectedLabelColor = Color(0xFF152029)),
                    label = { Text(stringResource(R.string.story_score_cue_short, cue)) },
                    modifier = Modifier.sizeIn(minWidth = 48.dp, minHeight = 48.dp)
                        .semantics { contentDescription = label })
            }
        }
    }
}
