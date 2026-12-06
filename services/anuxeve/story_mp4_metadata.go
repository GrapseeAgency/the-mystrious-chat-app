package main

import (
	"bytes"
	"encoding/binary"
	"errors"
)

const storyMP4XMPUUID = "\xbe\x7a\xcf\xcb\x97\xa9\x42\xe8\x9c\x71\x99\x94\x91\xe3\xaf\xac"

// Removes common container-level user metadata without moving any audio/video
// samples or rewriting the timing and geometry of their tracks. Replacing a
// metadata box with an equal-sized free box keeps chunk offsets meaningful.
func stripStoryMP4UserMetadata(source []byte) ([]byte, error) {
	if len(source) < 16 || len(source) > perFileLimit {
		return nil, errors.New("invalid story MP4 size")
	}
	output := source
	copied := false
	seen := 0
	var hasType, hasMovie, hasMedia bool
	var walk func(int, int, int) error
	walk = func(start, end, depth int) error {
		if depth > 8 {
			return errors.New("unexpected MP4 container nesting")
		}
		for offset := start; offset < end; {
			seen++
			if seen > 16384 || end-offset < 8 {
				return errors.New("invalid MP4 box layout")
			}
			header := 8
			size := uint64(binary.BigEndian.Uint32(source[offset : offset+4]))
			kind := string(source[offset+4 : offset+8])
			switch size {
			case 0:
				size = uint64(end - offset)
			case 1:
				if end-offset < 16 {
					return errors.New("invalid extended MP4 box")
				}
				size = binary.BigEndian.Uint64(source[offset+8 : offset+16])
				header = 16
			}
			if size < uint64(header) || size > uint64(end-offset) {
				return errors.New("invalid MP4 box size")
			}
			next := offset + int(size)
			if depth == 0 {
				switch kind {
				case "ftyp":
					hasType = true
				case "moov":
					hasMovie = true
				case "mdat":
					hasMedia = true
				}
			}
			switch kind {
			case "moov", "trak", "mdia":
				if err := walk(offset+header, next, depth+1); err != nil {
					return err
				}
			}
			if kind == "uuid" && next-offset-header < 16 {
				return errors.New("invalid MP4 UUID box")
			}
			remove := oneOf(kind, "udta", "meta", "loci", "\xa9xyz", "XMP_") ||
				kind == "uuid" && string(source[offset+header:offset+header+16]) == storyMP4XMPUUID
			if remove {
				if !copied {
					output = bytes.Clone(source)
					copied = true
				}
				copy(output[offset+4:offset+8], "free")
				clear(output[offset+header : next])
			}
			offset = next
		}
		return nil
	}
	if err := walk(0, len(source), 0); err != nil {
		return nil, err
	}
	if !hasType || !hasMovie || !hasMedia {
		return nil, errors.New("missing MP4 movie or media")
	}
	return output, nil
}
