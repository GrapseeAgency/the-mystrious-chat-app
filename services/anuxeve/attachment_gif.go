package main

import (
	"bytes"
	"encoding/binary"
	"image/gif"
)

const (
	gifAttachmentMaxBytes = 8 * 1024 * 1024
	gifAttachmentMaxAxis  = 2048
	gifAttachmentMaxFrames = 180
	// Count a full logical canvas for every frame even when the GIF stores
	// partial rectangles. This also bounds playback compositing on devices.
	gifAttachmentMaxCanvasPixels = 24_000_000
)

// Check all frame geometry and the amount of compositing before allowing the
// standard decoder to allocate any frame buffers. A magic number alone is not
// a safe image admission rule. Preserve original, verified animation bytes.
func validAttachmentGIF(data []byte) bool {
	if len(data) < 14 || len(data) > gifAttachmentMaxBytes ||
		(string(data[:6]) != "GIF87a" && string(data[:6]) != "GIF89a") {
		return false
	}
	read16 := func(i int) int { return int(binary.LittleEndian.Uint16(data[i : i+2])) }
	width, height := read16(6), read16(8)
	if width < 1 || height < 1 || width > gifAttachmentMaxAxis || height > gifAttachmentMaxAxis {
		return false
	}
	cursor := 13
	skipPalette := func(flags byte) bool {
		if flags&0x80 != 0 {
			cursor += 3 * (1 << (1 + (flags & 7)))
		}
		return cursor < len(data)
	}
	skipBlocks := func() bool {
		for cursor < len(data) {
			n := int(data[cursor])
			cursor++
			if n == 0 {
				return true
			}
			cursor += n
		}
		return false
	}
	if !skipPalette(data[10]) {
		return false
	}
	frames := 0
	for cursor < len(data) {
		marker := data[cursor]
		cursor++
		switch marker {
		case 0x21: // Extension and a terminated sequence of data sub-blocks.
			if cursor >= len(data) { return false }
			cursor++ // extension label
			if !skipBlocks() { return false }
		case 0x2c: // Image descriptor, optional local palette, compressed pixels.
			if len(data)-cursor < 9 { return false }
			x, y := read16(cursor), read16(cursor+2)
			w, h := read16(cursor+4), read16(cursor+6)
			flags := data[cursor+8]
			cursor += 9
			frames++
			if w < 1 || h < 1 || x+w > width || y+h > height ||
				frames > gifAttachmentMaxFrames || int64(width)*int64(height)*int64(frames) > gifAttachmentMaxCanvasPixels ||
				!skipPalette(flags) {
				return false
			}
			cursor++ // minimum LZW code size; decoder validates the value.
			if !skipBlocks() { return false }
		case 0x3b: // Trailer. Do not accept an unrelated payload appended to it.
			if frames == 0 || cursor != len(data) { return false }
			decoded, err := gif.DecodeAll(bytes.NewReader(data))
			return err == nil && len(decoded.Image) == frames &&
				decoded.Config.Width == width && decoded.Config.Height == height
		default:
			return false
		}
	}
	return false
}
