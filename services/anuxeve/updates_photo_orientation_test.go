package main

import (
	"encoding/binary"
	"image"
	"image/color"
	"testing"
)

func updatesOrientationHeader(endian binary.ByteOrder, magic string, orientation uint16) []byte {
	tiff := make([]byte, 26)
	copy(tiff[:2], magic)
	endian.PutUint16(tiff[2:4], 42)
	endian.PutUint32(tiff[4:8], 8)
	endian.PutUint16(tiff[8:10], 1)
	endian.PutUint16(tiff[10:12], 0x0112)
	endian.PutUint16(tiff[12:14], 3)
	endian.PutUint32(tiff[14:18], 1)
	endian.PutUint16(tiff[18:20], orientation)
	payload := append([]byte("Exif\x00\x00"), tiff...)
	header := []byte{0xff, 0xd8, 0xff, 0xe1, 0, byte(len(payload) + 2)}
	return append(append(header, payload...), 0xff, 0xda)
}

func TestUpdatesJPEGOrientationHeaders(t *testing.T) {
	little := updatesOrientationHeader(binary.LittleEndian, "II", 6)
	big := updatesOrientationHeader(binary.BigEndian, "MM", 7)
	badOffset := updatesOrientationHeader(binary.BigEndian, "MM", 8)
	binary.BigEndian.PutUint32(badOffset[16:20], 0xffffffff)
	cases := []struct {
		name string
		raw  []byte
		want uint16
	}{
		{"little endian", little, 6},
		{"big endian", big, 7},
		{"missing tag", []byte{0xff, 0xd8, 0xff, 0xd9}, 1},
		{"invalid value", updatesOrientationHeader(binary.BigEndian, "MM", 9), 1},
		{"metadata offset outside its segment", badOffset, 1},
		{"truncated segment", little[:16], 1},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			if got := updatesJPEGOrientation(tc.raw); got != tc.want {
				t.Fatalf("orientation = %d; want %d", got, tc.want)
			}
		})
	}
}

func TestUpdatesPhotoOrientationRaster(t *testing.T) {
	src := image.NewGray(image.Rect(4, 7, 7, 9))
	for i, v := range []byte("ABCDEF") {
		src.SetGray(4+i%3, 7+i/3, color.Gray{Y: v})
	}
	matrices := []struct {
		width, height int
		pixels        string
	}{
		{3, 2, "ABCDEF"}, {3, 2, "CBAFED"}, {3, 2, "FEDCBA"}, {3, 2, "DEFABC"},
		{2, 3, "ADBECF"}, {2, 3, "DAEBFC"}, {2, 3, "FCEBDA"}, {2, 3, "CFBEAD"},
	}
	for i, want := range matrices {
		photo := updatesOrientPhoto(src, uint16(i+1))
		bounds := photo.Bounds()
		if bounds.Dx() != want.width || bounds.Dy() != want.height {
			t.Fatalf("orientation %d bounds = %s", i+1, bounds)
		}
		got := make([]byte, 0, len(want.pixels))
		for y := bounds.Min.Y; y < bounds.Max.Y; y++ {
			for x := bounds.Min.X; x < bounds.Max.X; x++ {
				got = append(got, color.GrayModel.Convert(photo.At(x, y)).(color.Gray).Y)
			}
		}
		if string(got) != want.pixels {
			t.Fatalf("orientation %d pixels = %s; want %s", i+1, got, want.pixels)
		}
	}
}
