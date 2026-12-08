package main

import (
	"bufio"
	"bytes"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"os"
	"path/filepath"
	"regexp"
	"sort"
	"strings"
)

const (
	updatesPhotoReviewMaxPairs = 20000
	updatesPhotoReviewMaxFiles = 4000
)

var updatesPhotoReviewFile = regexp.MustCompile("^[a-zA-Z0-9][a-zA-Z0-9_-]{0,95}\\.(png|jpeg|jpg)$")

type updatesPhotoReviewImage struct {
	digest    [sha256.Size]byte
	signature updatesPhotoSignature
}

type updatesPhotoReviewResult struct {
	BackupTrueMatches  int      `json:"backup_true_matches"`
	BackupFalseMatches int      `json:"backup_false_matches"`
	TrueMatches       int      `json:"true_matches"`
	MissedMatches     int      `json:"missed_matches"`
	AbstainedMatches  int      `json:"abstained_matches"`
	FalseMatches      int      `json:"false_matches"`
	TrueNonMatches    int      `json:"true_nonmatches"`
	AbstainedDistinct int      `json:"abstained_distinct"`
	MatchRecall       *float64 `json:"match_recall"`
	FalseMatchRate    *float64 `json:"false_match_rate"`
	ScoredFalseRate   *float64 `json:"false_match_rate_among_scored_distinct"`
}

func (s *updatesPhotoReviewResult) record(same, scored, match, backup bool) {
	switch {
	case same && !scored:
		s.AbstainedMatches++
	case same && match:
		s.TrueMatches++
		if backup {
			s.BackupTrueMatches++
		}
	case same:
		s.MissedMatches++
	case !scored:
		s.AbstainedDistinct++
	case match:
		s.FalseMatches++
		if backup {
			s.BackupFalseMatches++
		}
	default:
		s.TrueNonMatches++
	}
}

type updatesPhotoReviewPair struct {
	PrimaryOnly   updatesPhotoReviewResult `json:"primary_only"`
	WithBackup    updatesPhotoReviewResult `json:"with_backup"`
	DecidedSame   int                      `json:"same_pairs_newly_scored"`
	DecidedOthers int                      `json:"distinct_pairs_newly_scored"`
}

func (s *updatesPhotoReviewPair) record(same bool, left, right updatesPhotoSignature) {
	mode := left.comparison(right)
	match := left.closeTo(right)
	s.PrimaryOnly.record(same, mode == updatesPhotoPrimary, match && mode == updatesPhotoPrimary, false)
	s.WithBackup.record(same, mode != updatesPhotoUnscored, match, mode == updatesPhotoBackup)
	if mode == updatesPhotoBackup {
		if same {
			s.DecidedSame++
		} else {
			s.DecidedOthers++
		}
	}
}

func (s *updatesPhotoReviewPair) rates() {
	s.PrimaryOnly.rates()
	s.WithBackup.rates()
}

func updatesPhotoReviewRatio(n, d int) *float64 {
	if d == 0 {
		return nil
	}
	rate := float64(n) / float64(d)
	return &rate
}

func (s *updatesPhotoReviewResult) rates() {
	s.MatchRecall = updatesPhotoReviewRatio(s.TrueMatches, s.TrueMatches+s.MissedMatches+s.AbstainedMatches)
	s.FalseMatchRate = updatesPhotoReviewRatio(s.FalseMatches, s.FalseMatches+s.TrueNonMatches+s.AbstainedDistinct)
	s.ScoredFalseRate = updatesPhotoReviewRatio(s.FalseMatches, s.FalseMatches+s.TrueNonMatches)
}

func readUpdatesPhotoReviewImage(root, name string) (updatesPhotoReviewImage, error) {
	var result updatesPhotoReviewImage
	if !updatesPhotoReviewFile.MatchString(name) {
		return result, errors.New("invalid photo file name")
	}
	path := filepath.Join(root, name)
	info, err := os.Lstat(path)
	if err != nil || !info.Mode().IsRegular() || info.Size() < 1 || info.Size() > perFileLimit {
		return result, errors.New("photo must be an eligible regular file")
	}
	f, err := os.Open(path)
	if err != nil {
		return result, errors.New("could not open photo")
	}
	defer f.Close()
	opened, err := f.Stat()
	if err != nil || !os.SameFile(info, opened) {
		return result, errors.New("photo changed while opening")
	}
	raw, err := io.ReadAll(io.LimitReader(f, perFileLimit+1))
	if err != nil || len(raw) == 0 || len(raw) > perFileLimit || int64(len(raw)) != opened.Size() {
		return result, errors.New("photo exceeds input bounds or changed while reading")
	}
	kind := http.DetectContentType(raw)
	if kind != "image/jpeg" && kind != "image/png" {
		return result, errors.New("only JPEG and PNG are eligible")
	}
	_, signature, err := updatesCleanMedia(kind, raw, true)
	if err != nil {
		return result, errors.New("photo does not meet upload requirements")
	}
	result.digest = sha256.Sum256(raw)
	result.signature = parseUpdatesPhotoSignature(signature)
	return result, nil
}

// Run offline on study assets only. No network, accounts, DB, or per-image
// fingerprints are needed in the result. Observed rates are not rollout gates.
func reviewUpdatesPhotos(root string, pairs io.Reader, out io.Writer) error {
	info, err := os.Stat(root)
	if err != nil || !info.IsDir() {
		return errors.New("a local study asset directory is required")
	}
	all := &updatesPhotoReviewPair{}
	cohorts := make(map[string]*updatesPhotoReviewPair)
	files := make(map[string]updatesPhotoReviewImage)
	seen := make(map[[2][sha256.Size]byte]struct{})
	evidence := sha256.New()
	evidence.Write([]byte("anuxeve-updates-photo-review-v1\n"))
	load := func(name string) (updatesPhotoReviewImage, error) {
		if result, ok := files[name]; ok {
			return result, nil
		}
		if len(files) >= updatesPhotoReviewMaxFiles {
			return updatesPhotoReviewImage{}, errors.New("too many image files")
		}
		result, err := readUpdatesPhotoReviewImage(root, name)
		if err == nil {
			files[name] = result
		}
		return result, err
	}
	scan := bufio.NewScanner(pairs)
	scan.Buffer(make([]byte, 1024), 2048)
	if !scan.Scan() || scan.Text() != "label,cohort,left,right" {
		return errors.New("expected exact header label,cohort,left,right")
	}
	line := 1
	for scan.Scan() {
		line++
		if len(seen) >= updatesPhotoReviewMaxPairs {
			return errors.New("too many photo pairs")
		}
		field := strings.Split(scan.Text(), ",")
		if len(field) != 4 || (field[0] != "same" && field[0] != "distinct") {
			return fmt.Errorf("row %d: expected same or distinct and four unquoted fields", line)
		}
		label, cohort := field[0], field[1]
		switch cohort {
		case "resize", "jpeg-reencode", "format-change", "crop", "rotation",
			"lookalike", "screenshot", "low-detail", "unrelated", "other":
		default:
			return fmt.Errorf("row %d: unsupported cohort", line)
		}
		left, err := load(field[2])
		if err != nil {
			return fmt.Errorf("row %d left: %w", line, err)
		}
		right, err := load(field[3])
		if err != nil {
			return fmt.Errorf("row %d right: %w", line, err)
		}
		if left.digest == right.digest {
			return fmt.Errorf("row %d: byte-identical uploads belong to exact-match review", line)
		}
		key := [2][sha256.Size]byte{left.digest, right.digest}
		if bytes.Compare(key[0][:], key[1][:]) > 0 {
			key[0], key[1] = key[1], key[0]
		}
		if _, duplicate := seen[key]; duplicate {
			return fmt.Errorf("row %d: duplicate pair, including reversed names or file aliases", line)
		}
		seen[key] = struct{}{}
		evidence.Write(key[0][:])
		evidence.Write(key[1][:])
		evidence.Write([]byte(label + "," + cohort + "\n"))
		all.record(label == "same", left.signature, right.signature)
		if cohorts[cohort] == nil {
			cohorts[cohort] = &updatesPhotoReviewPair{}
		}
		cohorts[cohort].record(label == "same", left.signature, right.signature)
	}
	if err := scan.Err(); err != nil {
		return errors.New("could not read the bounded photo-pair manifest")
	}
	all.rates()
	if all.WithBackup.MatchRecall == nil || all.WithBackup.FalseMatchRate == nil {
		return errors.New("the study must include both same-photo and distinct-photo pairs")
	}
	groups := make([]string, 0, len(cohorts))
	for group, score := range cohorts {
		score.rates()
		groups = append(groups, group)
	}
	sort.Strings(groups)
	type cohortResult struct {
		Cohort string                    `json:"cohort"`
		Counts *updatesPhotoReviewResult `json:"result"`
		Paired *updatesPhotoReviewPair   `json:"paired"`
	}
	byCohort := make([]cohortResult, 0, len(cohorts))
	for _, group := range groups {
		byCohort = append(byCohort, cohortResult{group, &cohorts[group].WithBackup, cohorts[group]})
	}
	return json.NewEncoder(out).Encode(map[string]any{
		"schema": "anuxeve-updates-photo-review-v3", "rank_version": updatesPhotoRankVersion,
		"ordered_study_sha256": hex.EncodeToString(evidence.Sum(nil)),
		"pairs": len(seen), "overall": &all.WithBackup, "paired": all, "by_cohort": byCohort,
	})
}
