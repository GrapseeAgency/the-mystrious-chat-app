package main

import (
	"context"
	"database/sql"
	"encoding/binary"
	"image"
	"math/bits"
)

const updatesPhotoSignatureSize = 37

type updatesPhotoSignature struct {
	horizontal, vertical uint64
	wideDown, wideAcross uint64
	aspect               uint16
	red, green, blue     uint8
}

func updatesPhotoReady(ctx context.Context, db *sql.DB) bool {
	var ready bool
	err := db.QueryRowContext(ctx, `SELECT EXISTS(
		SELECT 1 FROM pg_attribute WHERE attrelid=to_regclass('update_media')
		AND attname='photo_signature_v3' AND atttypid='bytea'::regtype AND NOT attisdropped)
		AND EXISTS(SELECT 1 FROM pg_trigger WHERE tgrelid=to_regclass('update_media')
		AND tgname='update_media_prune_nonpublic_photo_signature' AND tgenabled IN ('O','A')
		AND tgdeferrable AND tginitdeferred AND NOT tgisinternal)
		AND EXISTS(SELECT 1 FROM pg_attribute WHERE attrelid=to_regclass('update_media')
		AND attname='photo_signature_epoch' AND atttypid='bigint'::regtype AND NOT attisdropped)
		AND EXISTS(SELECT 1 FROM pg_attribute WHERE attrelid=to_regclass('accounts')
		AND attname='updates_photo_epoch' AND atttypid='bigint'::regtype AND attnotnull AND NOT attisdropped)
		AND EXISTS(SELECT 1 FROM pg_trigger WHERE tgrelid=to_regclass('accounts')
		AND tgname='update_account_photo_privacy_epoch' AND tgenabled IN ('O','A') AND NOT tgisinternal)`).Scan(&ready)
	return err == nil && ready
}

type updatesPhotoSample struct {
	at, weight int
}

const updatesPhotoBinSamples = 32

// Coordinates use ninths of a source pixel, so adjacent bins share a precise
// boundary even when neither dimension is divisible by nine.
func updatesPhotoAxis(length, origin int) [9][]updatesPhotoSample {
	var bins [9][]updatesPhotoSample
	for i := range bins {
		start, end := i*length, (i+1)*length
		first, last := start/9, (end+8)/9
		step := (last - first + updatesPhotoBinSamples - 1) / updatesPhotoBinSamples
		for x := first; x < last; x += step {
			lo, hi := max(start, x*9), min(end, (x+step)*9)
			bins[i] = append(bins[i], updatesPhotoSample{origin + (lo+hi-1)/18, hi - lo})
		}
	}
	return bins
}

// Pool each tile by area before comparing its gradients. The per-axis cap
// keeps work bounded even for large photos; smaller tiles use every pixel.
func makeUpdatesPhotoSignature(img image.Image) []byte {
	b := img.Bounds()
	w, h := b.Dx(), b.Dy()
	if w < 36 || h < 36 || w > 6000 || h > 6000 || int64(w)*int64(h) > 16000000 ||
		w > 4*h || h > 4*w {
		return nil
	}
	xAxis, yAxis := updatesPhotoAxis(w, b.Min.X), updatesPhotoAxis(h, b.Min.Y)
	area := uint64(w) * uint64(h)
	var grid [9][9]int
	var red, green, blue uint64
	lo, hi := 255, 0
	for y := range grid {
		for x := range grid[y] {
			var tr, tg, tb uint64
			for _, row := range yAxis[y] {
				for _, col := range xAxis[x] {
					r, g, bl, a := img.At(col.at, row.at).RGBA()
					if a != 65535 {
						return nil
					}
					weight := uint64(col.weight) * uint64(row.weight)
					tr += uint64(r>>8) * weight
					tg += uint64(g>>8) * weight
					tb += uint64(bl>>8) * weight
				}
			}
			red, green, blue = red+tr, green+tg, blue+tb
			v := int((77*tr + 150*tg + 29*tb + 128*area) / (256 * area))
			lo, hi = min(lo, v), max(hi, v)
			grid[y][x] = v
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
		horizontal, vertical = 0, 0
	}
	wideDown, wideAcross := updatesPhotoWideSignature(grid)
	if horizontal == 0 && wideDown == 0 {
		return nil
	}
	out := make([]byte, updatesPhotoSignatureSize)
	binary.BigEndian.PutUint64(out[:8], horizontal)
	binary.BigEndian.PutUint64(out[8:16], vertical)
	binary.BigEndian.PutUint16(out[16:18], uint16((1024*w+h/2)/h))
	out[18], out[19], out[20] = uint8(red/(81*area)), uint8(green/(81*area)), uint8(blue/(81*area))
	binary.BigEndian.PutUint64(out[21:29], wideDown)
	binary.BigEndian.PutUint64(out[29:37], wideAcross)
	return out
}

// Long-baseline comparisons recover texture whose local gradients are too
// weak after pooling. Require contrast in each quadrant of both comparisons
// so a single prominent patch cannot supply the whole backup signature.
func updatesPhotoWideSignature(grid [9][9]int) (uint64, uint64) {
	var down, across uint64
	var quadrant [4][2]int
	for y := 0; y < 8; y++ {
		for x := 0; x < 8; x++ {
			q := (y/4)*2 + x/4
			dstX, dstY := (x+3)%9, (y+3)%9
			dd := grid[dstY][x] - grid[y][x]
			da := grid[y][dstX] - grid[y][x]
			down <<= 1
			across <<= 1
			if dd > 3 {
				down |= 1
			}
			if da > 3 {
				across |= 1
			}
			if dd > 16 || dd < -16 {
				quadrant[q][0]++
			}
			if da > 16 || da < -16 {
				quadrant[q][1]++
			}
		}
	}
	for _, q := range quadrant {
		if q[0] < 4 || q[1] < 4 {
			return 0, 0
		}
	}
	if !updatesPhotoBitsInformative(down) || !updatesPhotoBitsInformative(across) {
		return 0, 0
	}
	return down, across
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
		wideDown:   binary.BigEndian.Uint64(raw[21:29]),
		wideAcross: binary.BigEndian.Uint64(raw[29:37]),
		aspect:     binary.BigEndian.Uint16(raw[16:18]),
		red:        raw[18],
		green:      raw[19],
		blue:       raw[20],
	}
	if !updatesPhotoBitsInformative(s.horizontal) || !updatesPhotoBitsInformative(s.vertical) {
		s.horizontal, s.vertical = 0, 0
	}
	if !updatesPhotoBitsInformative(s.wideDown) || !updatesPhotoBitsInformative(s.wideAcross) {
		s.wideDown, s.wideAcross = 0, 0
	}
	if s.aspect < 256 || s.aspect > 4096 || (s.horizontal == 0 && s.wideDown == 0) {
		return updatesPhotoSignature{}
	}
	return s
}

type updatesPhotoComparison uint8

const (
	updatesPhotoUnscored updatesPhotoComparison = iota
	updatesPhotoPrimary
	updatesPhotoBackup
)

func (s updatesPhotoSignature) comparison(t updatesPhotoSignature) updatesPhotoComparison {
	if s.aspect == 0 || t.aspect == 0 {
		return updatesPhotoUnscored
	}
	if s.horizontal != 0 && t.horizontal != 0 {
		return updatesPhotoPrimary
	}
	if s.wideDown != 0 && t.wideDown != 0 {
		return updatesPhotoBackup
	}
	return updatesPhotoUnscored
}

func (s updatesPhotoSignature) closeTo(t updatesPhotoSignature) bool {
	mode := s.comparison(t)
	if mode == updatesPhotoUnscored {
		return false
	}
	if (int(max(s.aspect, t.aspect))-int(min(s.aspect, t.aspect)))*100 > int(min(s.aspect, t.aspect))*3 {
		return false
	}
	for _, c := range [3][2]uint8{{s.red, t.red}, {s.green, t.green}, {s.blue, t.blue}} {
		if max(c[0], c[1])-min(c[0], c[1]) > 10 {
			return false
		}
	}
	if mode == updatesPhotoPrimary {
		h, v := bits.OnesCount64(s.horizontal^t.horizontal), bits.OnesCount64(s.vertical^t.vertical)
		return h <= 5 && v <= 5 && h+v <= 8
	}
	for _, c := range [3][2]uint8{{s.red, t.red}, {s.green, t.green}, {s.blue, t.blue}} {
		if max(c[0], c[1])-min(c[0], c[1]) > 6 {
			return false
		}
	}
	w := int(min(s.aspect, t.aspect))
	if (int(max(s.aspect, t.aspect))-w)*100 > w {
		return false
	}
	down, across := bits.OnesCount64(s.wideDown^t.wideDown), bits.OnesCount64(s.wideAcross^t.wideAcross)
	return down <= 2 && across <= 2 && down+across <= 3
}
