package main

import (
	"encoding/binary"
	"image"
	"image/color"
)

// Only the primary TIFF orientation tag is needed. Limit the search to JPEG
// headers and never follow thumbnail or subsidiary IFD pointers. The pixels
// are still decoded by image/jpeg, not by the metadata reader.
func updatesJPEGOrientation(raw []byte) uint16 {
	if len(raw) < 2 || raw[0] != 0xff || raw[1] != 0xd8 {
		return 1
	}
	const maxHeader = 1 << 20
	if len(raw) > maxHeader {
		raw = raw[:maxHeader]
	}
	for i := 2; i < len(raw); {
		if raw[i] != 0xff {
			break
		}
		for i < len(raw) && raw[i] == 0xff {
			i++
		}
		if i == len(raw) {
			break
		}
		marker := raw[i]
		i++
		switch {
		case marker == 0xda || marker == 0xd9 || marker == 0x00 || marker == 0xd8:
			return 1
		case marker == 0x01 || marker >= 0xd0 && marker <= 0xd7:
			continue
		}
		if len(raw)-i < 2 {
			break
		}
		n := int(binary.BigEndian.Uint16(raw[i : i+2]))
		if n < 2 || n > len(raw)-i {
			break
		}
		payload := raw[i+2 : i+n]
		if marker == 0xe1 && len(payload) >= 6 && string(payload[:6]) == "Exif\x00\x00" {
			if orientation := updatesTIFFOrientation(payload[6:]); orientation != 0 {
				return orientation
			}
		}
		i += n
	}
	return 1
}

// Return zero when this metadata segment has no valid orientation.
func updatesTIFFOrientation(tiff []byte) uint16 {
	if len(tiff) < 8 {
		return 0
	}
	var endian binary.ByteOrder
	switch string(tiff[:2]) {
	case "II":
		endian = binary.LittleEndian
	case "MM":
		endian = binary.BigEndian
	default:
		return 0
	}
	if endian.Uint16(tiff[2:4]) != 42 {
		return 0
	}
	offset := endian.Uint32(tiff[4:8])
	if offset < 8 || uint64(offset) > uint64(len(tiff)-2) {
		return 0
	}
	ifd := tiff[int(offset):]
	count := int(endian.Uint16(ifd[:2]))
	if count > (len(ifd)-2)/12 {
		return 0
	}
	for i := 0; i < count; i++ {
		entry := ifd[2+12*i : 14+12*i]
		if endian.Uint16(entry[:2]) != 0x0112 {
			continue
		}
		if endian.Uint16(entry[2:4]) != 3 || endian.Uint32(entry[4:8]) != 1 {
			return 0
		}
		v := endian.Uint16(entry[8:10])
		if v >= 1 && v <= 8 {
			return v
		}
		return 0
	}
	return 0
}

func updatesOrientPhoto(src image.Image, orientation uint16) image.Image {
	if orientation < 2 || orientation > 8 {
		return src
	}
	source := src.Bounds()
	width, height := source.Dx(), source.Dy()
	if orientation >= 5 {
		width, height = height, width
	}
	return updatesOrientedPhoto{
		Image: src, source: source, output: image.Rect(0, 0, width, height), orientation: orientation,
	}
}

// A view instead of a second full-sized raster keeps memory bounded. Both
// re-encoding and the optional similarity signature see the same pixels.
type updatesOrientedPhoto struct {
	image.Image
	source, output image.Rectangle
	orientation    uint16
}

func (p updatesOrientedPhoto) Bounds() image.Rectangle { return p.output }

func (p updatesOrientedPhoto) At(x, y int) color.Color {
	if !image.Pt(x, y).In(p.output) {
		return color.Transparent
	}
	w, h := p.source.Dx(), p.source.Dy()
	switch p.orientation {
	case 2:
		x = w - 1 - x
	case 3:
		x, y = w-1-x, h-1-y
	case 4:
		y = h - 1 - y
	case 5:
		x, y = y, x
	case 6:
		x, y = y, h-1-x
	case 7:
		x, y = w-1-y, h-1-x
	case 8:
		x, y = w-1-y, x
	}
	return p.Image.At(x+p.source.Min.X, y+p.source.Min.Y)
}
