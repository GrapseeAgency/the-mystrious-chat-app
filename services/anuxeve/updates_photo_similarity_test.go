package main

import (
	"context"
	"image"
	"image/color"
	"slices"
	"strings"
	"testing"
)

func updatesPhotoFixture(cell int, tint uint8) *image.RGBA {
	img := image.NewRGBA(image.Rect(7, 11, 7+9*cell, 11+9*cell))
	for y := 0; y < 9*cell; y++ {
		for x := 0; x < 9*cell; x++ {
			v := uint8(24 + ((x/cell*13+y/cell*7+x/cell*(y/cell)*3)%11)*18)
			img.SetRGBA(x+7, y+11, color.RGBA{R: v + tint, G: v, B: v, A: 255})
		}
	}
	return img
}

func TestUpdatesPhotoSignatureConservative(t *testing.T) {
	original := parseUpdatesPhotoSignature(makeUpdatesPhotoSignature(updatesPhotoFixture(8, 0)))
	resized := parseUpdatesPhotoSignature(makeUpdatesPhotoSignature(updatesPhotoFixture(12, 0)))
	if original.aspect == 0 || !original.closeTo(resized) {
		t.Fatalf("expected a signature that survives an exact full-frame resize: %+v %+v", original, resized)
	}
	recolored := parseUpdatesPhotoSignature(makeUpdatesPhotoSignature(updatesPhotoFixture(12, 40)))
	if recolored.aspect == 0 || original.closeTo(recolored) || resized.closeTo(updatesPhotoSignature{}) {
		t.Fatal("visual matching accepted a large color shift or a missing signature")
	}
	if makeUpdatesPhotoSignature(image.NewRGBA(image.Rect(0, 0, 72, 72))) != nil {
		t.Fatal("transparent image should not yield a signature")
	}
	flat := image.NewGray(image.Rect(0, 0, 72, 72))
	if makeUpdatesPhotoSignature(flat) != nil {
		t.Fatal("flat opaque image should not yield a signature")
	}
}

func TestUpdatesPhotoDiversityDoesNotRemovePosts(t *testing.T) {
	photo := parseUpdatesPhotoSignature(makeUpdatesPhotoSignature(updatesPhotoFixture(8, 0)))
	resized := parseUpdatesPhotoSignature(makeUpdatesPhotoSignature(updatesPhotoFixture(12, 0)))
	rows := []updatesCandidate{
		{id: "first", canonical: "first", author: "a", actor: "a", score: 10, mediaKey: "a", photo: photo},
		{id: "repeat", canonical: "repeat", author: "b", actor: "b", score: 9, mediaKey: "b", photo: resized},
		{id: "other", canonical: "other", author: "c", actor: "c", score: 8},
	}
	got, err := selectUpdatesSlate(context.Background(), rows, 3)
	if err != nil || !slices.Equal(got, []string{"first", "other", "repeat"}) {
		t.Fatalf("near-repeat must move down but remain eligible: %v, %v", got, err)
	}
	if strings.Contains(updatesCandidateRows, "photo_signature_v1") ||
		strings.Contains(updatesFallbackRows, "photo_signature_v1") ||
		!strings.Contains(updatesPhotoCandidateRows, "photo_signature_v1") {
		t.Fatal("signature columns must only be accessed by the opted-in rich lane")
	}
}
