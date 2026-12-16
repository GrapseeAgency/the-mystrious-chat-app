package app.pulse.android.mirror

import java.nio.ByteBuffer
import java.nio.ByteOrder
import kotlin.math.cos
import kotlin.math.floor
import kotlin.math.min
import kotlin.math.roundToInt

/** Normalize ordinary PCM WAV input locally to the existing private upload contract. */
internal object ProfileSoundtrackWav {
    const val MAX_INPUT = 8 * 1024 * 1024
    private const val OUTPUT_RATE = 16_000
    private const val EXCERPT_FRAMES = 15 * OUTPUT_RATE
    private const val STEP_FRAMES = OUTPUT_RATE / 4
    private const val MAX_SOURCE_SECONDS = 45

    /** Longer canonical audio is kept locally. This is the only way to obtain its limited excerpt. */
    internal class LocalSource internal constructor(private val pcm: ByteArray) {
        private val frames = (pcm.size - 44) / 2
        private val lastStart = (frames - EXCERPT_FRAMES).coerceAtLeast(0)
        val maximumStep = (lastStart + STEP_FRAMES - 1) / STEP_FRAMES

        private fun start(step: Int): Int {
            require(step in 0..maximumStep)
            return minOf(step * STEP_FRAMES, lastStart)
        }

        fun startMillis(step: Int) = start(step) * 1000L / OUTPUT_RATE

        fun excerpt(step: Int): ByteArray {
            val first = start(step)
            if (maximumStep == 0) return pcm
            val length = EXCERPT_FRAMES * 2
            val clip = ByteArray(44 + length)
            pcm.copyInto(clip, endIndex = 44)
            val offset = 44 + 2 * first
            pcm.copyInto(clip, destinationOffset = 44, startIndex = offset, endIndex = offset + length)
            val header = ByteBuffer.wrap(clip).order(ByteOrder.LITTLE_ENDIAN)
            header.putInt(4, 36 + length)
            header.putInt(40, length)
            return clip
        }
    }

    fun prepareSource(bytes: ByteArray): LocalSource = LocalSource(convert(bytes, MAX_SOURCE_SECONDS))

    fun durationMillis(bytes: ByteArray): Long = (bytes.size - 44).coerceAtLeast(0) / 2 * 1000L / OUTPUT_RATE

    // The overlap replaces a circular jump with a real short transition. The
    // resulting WAV is the exact local preview and, only if saved, the upload.
    fun loopBlendFrames(bytes: ByteArray): Int =
        minOf(1_200, (bytes.size - 44) / 2 - OUTPUT_RATE / 2).coerceAtLeast(0)

    fun softenLoopJoin(bytes: ByteArray): ByteArray {
        require(bytes.size in 16_044..480_044 && bytes.size % 2 == 0)
        val source = ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN)
        fun tag(at: Int, text: String) = text.indices.all { bytes[at + it] == text[it].code.toByte() }
        require(tag(0, "RIFF") && tag(8, "WAVEfmt ") && tag(36, "data") &&
            source.getInt(4) == bytes.size - 8 && source.getInt(16) == 16 &&
            source.getShort(20).toInt() == 1 && source.getShort(22).toInt() == 1 &&
            source.getInt(24) == OUTPUT_RATE && source.getInt(28) == OUTPUT_RATE * 2 &&
            source.getShort(32).toInt() == 2 && source.getShort(34).toInt() == 16 &&
            source.getInt(40) == bytes.size - 44)
        val overlap = loopBlendFrames(bytes)
        require(overlap >= 320)
        val end = (bytes.size - 44) / 2 - overlap
        val result = bytes.copyOf(44 + end * 2)
        val output = ByteBuffer.wrap(result).order(ByteOrder.LITTLE_ENDIAN)
        output.putInt(4, result.size - 8)
        output.putInt(40, result.size - 44)
        repeat(overlap) { n ->
            val fromTail = source.getShort(44 + 2 * (end + n)).toDouble()
            val fromHead = source.getShort(44 + 2 * n).toDouble()
            val mix = (1.0 - cos(Math.PI * n / (overlap - 1))) * .5
            output.putShort(44 + 2 * n, (fromTail + (fromHead - fromTail) * mix).roundToInt().toShort())
        }
        return result
    }

    fun normalize(bytes: ByteArray): ByteArray = convert(bytes, 15)

    private fun convert(bytes: ByteArray, maxSeconds: Int): ByteArray {
        fun reject(): Nothing = throw IllegalArgumentException(
            "Choose a 0.5–$maxSeconds second mono or stereo 16-bit PCM WAV at 8–96 kHz (8 MiB max).",
        )
        if (bytes.size !in 44..MAX_INPUT) reject()
        val data = ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN)
        fun tag(offset: Int, label: String) = label.indices.all { bytes[offset + it] == label[it].code.toByte() }
        if (!tag(0, "RIFF") || !tag(8, "WAVE") || data.getInt(4).toLong() + 8 != bytes.size.toLong()) reject()
        var rate = 0
        var channels = 0
        var block = 0
        var start = -1
        var length = 0
        var offset = 12
        var chunks = 0
        while (offset < bytes.size) {
            if (++chunks > 96 || offset > bytes.size - 8) reject()
            val size = data.getInt(offset + 4)
            val first = offset + 8
            if (size < 0 || size > bytes.size - first) reject()
            when {
                tag(offset, "fmt ") -> {
                    if (rate != 0 || size < 16 || data.getShort(first).toInt() != 1 ||
                        data.getShort(first + 14).toInt() != 16) reject()
                    channels = data.getShort(first + 2).toInt()
                    rate = data.getInt(first + 4)
                    block = data.getShort(first + 12).toInt()
                    if (rate !in 8_000..96_000 || channels !in 1..2 || block != channels * 2 ||
                        data.getInt(first + 8) != rate * block) reject()
                }
                tag(offset, "data") -> {
                    if (start >= 0) reject()
                    start = first; length = size
                }
            }
            offset = first + size + (size and 1)
            if (offset > bytes.size) reject()
        }
        if (rate == 0 || start < 0 || length % block != 0) reject()
        val frames = length / block
        if (frames.toLong() * 2 < rate || frames.toLong() > rate.toLong() * maxSeconds) reject()
        val outFrames = (frames.toLong() * OUTPUT_RATE / rate).toInt()
        val output = ByteBuffer.allocate(44 + outFrames * 2).order(ByteOrder.LITTLE_ENDIAN)
        fun putTag(value: String) { output.put(value.toByteArray(Charsets.US_ASCII)) }
        putTag("RIFF"); output.putInt(36 + 2 * outFrames); putTag("WAVE"); putTag("fmt ")
        output.putInt(16); output.putShort(1); output.putShort(1); output.putInt(OUTPUT_RATE)
        output.putInt(OUTPUT_RATE * 2); output.putShort(2); output.putShort(16)
        putTag("data"); output.putInt(2 * outFrames)
        fun sample(index: Int): Double {
            val off = start + min(index, frames - 1) * block
            val first = data.getShort(off).toDouble()
            return if (channels == 1) first else (first + data.getShort(off + 2)) * .5
        }
        val step = rate.toDouble() / OUTPUT_RATE
        repeat(outFrames) { i ->
            val left = i * step
            val point = floor(left).toInt()
            val value = if (step <= 1) {
                val mix = left - point
                (1 - mix) * sample(point) + mix * sample(point + 1)
            } else {
                // Average the covered input interval rather than dropping samples.
                val right = min(frames.toDouble(), left + step)
                var cursor = left
                var total = 0.0
                while (cursor < right) {
                    val k = floor(cursor).toInt()
                    val next = min(right, k + 1.0)
                    total += sample(k) * (next - cursor)
                    cursor = next
                }
                total / (right - left)
            }
            output.putShort(value.roundToInt().coerceIn(-32768, 32767).toShort())
        }
        return output.array()
    }
}
