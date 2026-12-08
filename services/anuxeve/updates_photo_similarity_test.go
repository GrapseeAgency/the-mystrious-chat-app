package main

import (
	"bytes"
	"encoding/json"
	"image/png"
	"os"
	"path/filepath"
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
	if strings.Contains(updatesCandidateRows, "photo_signature_v3") ||
		strings.Contains(updatesFallbackRows, "photo_signature_v3") ||
		!strings.Contains(updatesPhotoCandidateRows, "photo_signature_v3") {
		t.Fatal("signature columns must only be accessed by the opted-in rich lane")
	}
}

func TestUpdatesPhotoReviewRejectsAliasesAndReportsAbstentions(t *testing.T) {
	root := t.TempDir()
	save := func(name string, img image.Image) {
		t.Helper()
		var content bytes.Buffer
		if err := png.Encode(&content, img); err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(filepath.Join(root, name), content.Bytes(), 0600); err != nil {
			t.Fatal(err)
		}
	}
	save("original.png", updatesPhotoFixture(8, 0))
	save("alias.png", updatesPhotoFixture(8, 0))
	save("resized.png", updatesPhotoFixture(12, 0))
	save("flat.png", image.NewGray(image.Rect(0, 0, 72, 72)))
	manifest := "label,cohort,left,right\nsame,resize,original.png,resized.png\ndistinct,low-detail,original.png,flat.png\n"
	var out bytes.Buffer
	if err := reviewUpdatesPhotos(root, strings.NewReader(manifest), &out); err != nil {
		t.Fatal(err)
	}
	var report struct {
		Overall updatesPhotoReviewResult `json:"overall"`
		Pairs   int                      `json:"pairs"`
	}
	if err := json.Unmarshal(out.Bytes(), &report); err != nil {
		t.Fatal(err)
	}
	if report.Pairs != 2 || report.Overall.TrueMatches != 1 || report.Overall.AbstainedDistinct != 1 ||
		report.Overall.ScoredFalseRate != nil || report.Overall.FalseMatchRate == nil || *report.Overall.FalseMatchRate != 0 {
		t.Fatalf("unexpected evidence: %s", out.String())
	}
	if strings.Contains(out.String(), "original.png") {
		t.Fatal("report disclosed filenames")
	}
	out.Reset()
	dupe := manifest + "same,resize,resized.png,alias.png\n"
	if err := reviewUpdatesPhotos(root, strings.NewReader(dupe), &out); err == nil || !strings.Contains(err.Error(), "duplicate pair") || out.Len() != 0 {
		t.Fatalf("duplicate evidence must be rejected before output: %v", err)
	}
}

func TestUpdatesPhotoBinsConserveAreaAndStayBounded(t *testing.T) {
	for _, width := range []int{36, 119, 223, 6000} {
		for index, bin := range updatesPhotoAxis(width, -11) {
			start, end := index*width, (index+1)*width
			n := 0
			for _, sample := range bin {
				at := sample.at + 11
				if sample.weight <= 0 || at < start/9 || at >= (end+8)/9 {
					t.Fatalf("out-of-bounds sample: width %d bin %d %+v", width, index, sample)
				}
				n += sample.weight
			}
			if len(bin) > updatesPhotoBinSamples || n != width {
				t.Fatalf("lost area or exceeded cap: width %d bin %d weight=%d samples=%d", width, index, n, len(bin))
			}
		}
	}
}

func TestUpdatesPhotoBackupDoesNotOverridePrimaryDecline(t *testing.T) {
	const a uint64 = 0xAA55AA55AA55AA55
	const b uint64 = 0x55AA55AA55AA55AA
	first := updatesPhotoSignature{horizontal: a, vertical: a, wideDown: a, wideAcross: b, aspect: 1024}
	decline := updatesPhotoSignature{horizontal: b, vertical: b, wideDown: a, wideAcross: b, aspect: 1024}
	if first.closeTo(decline) {
		t.Fatal("backup overrode a meaningful disagreement")
	}
	decline.horizontal, decline.vertical = 0, 0
	if !first.closeTo(decline) {
		t.Fatal("identical backup signatures did not recover a missing primary")
	}
	decline.wideAcross ^= 7
	if first.closeTo(decline) {
		t.Fatal("backup accepted excessive disagreement in one direction")
	}
	decline.wideAcross = b
	decline.aspect = 1040
	if first.closeTo(decline) {
		t.Fatal("backup must use the narrower shape tolerance")
	}
	decline.aspect, decline.red = 1024, 7
	if first.closeTo(decline) {
		t.Fatal("backup must use the narrower color tolerance")
	}
}

func TestUpdatesPhotoReviewMeasuresOnlyComparableSignatures(t *testing.T) {
	const a uint64 = 0xAA55AA55AA55AA55
	const b uint64 = 0x55AA55AA55AA55AA
	primary := updatesPhotoSignature{horizontal: a, vertical: a, aspect: 1024}
	backup := updatesPhotoSignature{wideDown: a, wideAcross: b, aspect: 1024}

	var review updatesPhotoReviewPair
	review.record(false, primary, backup)
	if review.PrimaryOnly.AbstainedDistinct != 1 || review.WithBackup.AbstainedDistinct != 1 ||
		review.WithBackup.TrueNonMatches != 0 || review.DecidedOthers != 0 {
		t.Fatalf("incompatible signatures were counted as a decision: %+v", review)
	}

	both := primary
	both.wideDown, both.wideAcross = a, b
	review.record(true, both, backup)
	review.record(false, both, backup)
	if review.PrimaryOnly.AbstainedMatches != 1 || review.WithBackup.BackupTrueMatches != 1 ||
		review.WithBackup.BackupFalseMatches != 1 || review.DecidedSame != 1 || review.DecidedOthers != 1 {
		t.Fatalf("new backup decisions were not attributed accurately: %+v", review)
	}
}
