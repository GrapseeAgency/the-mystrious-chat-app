package main

import (
	"context"
	"database/sql"
	"encoding/binary"
	"image"
	"math/bits"
)

const updatesPhotoSignatureSize = 21

type updatesPhotoSignature struct {
	horizontal, vertical uint64
	aspect               uint16
	red, green, blue     uint8
}

func updatesPhotoReady(ctx context.Context, db *sql.DB) bool {
	var ready bool
	err := db.QueryRowContext(ctx, `SELECT EXISTS(
		SELECT 1 FROM pg_attribute WHERE attrelid=to_regclass('update_media')
		AND attname='photo_signature_v1' AND atttypid='bytea'::regtype AND NOT attisdropped)`).Scan(&ready)
	return err == nil && ready
}

// Compare the full frame at low resolution; this intentionally does not
// attempt to identify crops, rotations, or recolored versions.
func makeUpdatesPhotoSignature(img image.Image) []byte {
	b := img.Bounds()
	w, h := b.Dx(), b.Dy()
	if w < 36 || h < 36 || w > 4*h || h > 4*w {
		return nil
	}
	var grid [9][9]int
	var red, green, blue uint32
	lo, hi := 255, 0
	for y := range grid {
		for x := range grid[y] {
			var luma uint32
			for dy := 0; dy < 4; dy++ {
				for dx := 0; dx < 4; dx++ {
					r, g, bl, a := img.At(b.Min.X+((x*4+dx)*2+1)*w/72, b.Min.Y+((y*4+dy)*2+1)*h/72).RGBA()
					if a != 65535 {
						return nil
					}
					r, g, bl = r>>8, g>>8, bl>>8
					red, green, blue = red+r, green+g, blue+bl
					luma += 77*r + 150*g + 29*bl
				}
			}
			v := int((luma + 2048) / 4096)
			grid[y][x] = v
			lo, hi = min(lo, v), max(hi, v)
		}
	}
	if hi-lo < 40 {
		return nil
	}
	var horizontal, vertical uint64
	hEdges, vEdges := 0, 0
	for y := 0; y < 8; y++ {
		for x := 0; x < 8; x++ {
			horizontal <<= 1
			vertical <<= 1
			dx, dy := grid[y][x+1]-grid[y][x], grid[y+1][x]-grid[y][x]
			if dx > 2 {
				horizontal |= 1
			}
			if dy > 2 {
				vertical |= 1
			}
			if dx > 8 || dx < -8 {
				hEdges++
			}
			if dy > 8 || dy < -8 {
				vEdges++
			}
		}
	}
	if hEdges < 16 || vEdges < 16 || !updatesPhotoBitsInformative(horizontal) || !updatesPhotoBitsInformative(vertical) {
		return nil
	}
	out := make([]byte, updatesPhotoSignatureSize)
	binary.BigEndian.PutUint64(out[:8], horizontal)
	binary.BigEndian.PutUint64(out[8:16], vertical)
	binary.BigEndian.PutUint16(out[16:18], uint16((1024*w+h/2)/h))
	out[18], out[19], out[20] = uint8(red/1296), uint8(green/1296), uint8(blue/1296)
	return out
}

func updatesPhotoBitsInformative(v uint64) bool {
	n := bits.OnesCount64(v)
	return n >= 12 && n <= 52
}

func parseUpdatesPhotoSignature(raw []byte) updatesPhotoSignature {
	if len(raw) != updatesPhotoSignatureSize {
		return updatesPhotoSignature{}
	}
	s := updatesPhotoSignature{
		horizontal: binary.BigEndian.Uint64(raw[:8]),
		vertical:   binary.BigEndian.Uint64(raw[8:16]),
		aspect:     binary.BigEndian.Uint16(raw[16:18]),
		red:        raw[18],
		green:      raw[19],
		blue:       raw[20],
	}
	if s.aspect < 256 || s.aspect > 4096 || !updatesPhotoBitsInformative(s.horizontal) || !updatesPhotoBitsInformative(s.vertical) {
		return updatesPhotoSignature{}
	}
	return s
}

func (s updatesPhotoSignature) closeTo(t updatesPhotoSignature) bool {
	if s.aspect == 0 || t.aspect == 0 {
		return false
	}
	if (int(max(s.aspect, t.aspect))-int(min(s.aspect, t.aspect)))*100 > int(min(s.aspect, t.aspect))*3 {
		return false
	}
	for _, c := range [3][2]uint8{{s.red, t.red},{s.green, t.green},{s.blue, t.blue}} {
		if max(c[0],c[1])-min(c[0],c[1]) > 10 {
			return false
		}
	}
	h, v := bits.OnesCount64(s.horizontal^t.horizontal), bits.OnesCount64(s.vertical^t.vertical)
	return h <= 5 && v <= 5 && h+v <= 8
}
