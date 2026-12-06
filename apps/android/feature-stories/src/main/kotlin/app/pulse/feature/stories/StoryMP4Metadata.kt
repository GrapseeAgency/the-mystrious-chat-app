package app.pulse.feature.stories

import java.nio.ByteBuffer

private const val MP4_FORMAT = "Choose a playable MP4 Story video."

// Match the Story service's container scrub without moving any media bytes.
internal fun stripStoryMP4UserMetadata(source: ByteArray): ByteArray {
    val reader = ByteBuffer.wrap(source)
    val output = source.copyOf()
    val writer = ByteBuffer.wrap(output)
    var seen = 0
    var hasType = false
    var hasMovie = false
    var hasMedia = false
    fun walk(start: Int, end: Int, depth: Int) {
        require(depth <= 8) { MP4_FORMAT }
        var offset = start
        while (offset < end) {
            require(++seen <= 16384 && end - offset >= 8) { MP4_FORMAT }
            val kind = reader.getInt(offset + 4)
            var header = 8
            val size = when (val shortSize = reader.getInt(offset).toLong() and 0xffffffffL) {
                0L -> (end - offset).toLong()
                1L -> {
                    require(end - offset >= 16) { MP4_FORMAT }
                    header = 16
                    reader.getLong(offset + 8)
                }
                else -> shortSize
            }
            require(size >= header.toLong() && size <= (end - offset).toLong()) { MP4_FORMAT }
            val next = offset + size.toInt()
            val payload = offset + header
            if (depth == 0) {
                when (kind) {
                    0x66747970 -> hasType = true // ftyp
                    0x6d6f6f76 -> hasMovie = true // moov
                    0x6d646174 -> hasMedia = true // mdat
                    else -> Unit
                }
            }
            when (kind) {
                0x6d6f6f76, 0x7472616b, 0x6d646961 -> walk(payload, next, depth + 1) // moov, trak, mdia
                else -> Unit
            }
            val remove = when (kind) {
                0x75647461, 0x6d657461, 0x6c6f6369, 0xa978797a.toInt(), 0x584d505f -> true // udta, meta, loci, ©xyz, XMP_
                0x75756964 -> {
                    require(next - payload >= 16) { MP4_FORMAT }
                    reader.getLong(payload).toULong() == 0xbe7acfcb97a942e8uL &&
                        reader.getLong(payload + 8).toULong() == 0x9c71999491e3afacuL
                }
                else -> false
            }
            if (remove) {
                writer.putInt(offset + 4, 0x66726565) // free
                output.fill(0, payload, next)
            }
            offset = next
        }
    }
    walk(0, source.size, 0)
    require(hasType && hasMovie && hasMedia) { MP4_FORMAT }
    return output
}
