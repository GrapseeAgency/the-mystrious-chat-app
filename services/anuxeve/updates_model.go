package main

import (
	"bytes"
	"context"
	"crypto/sha256"
	"database/sql"
	"encoding/hex"
	"encoding/json"
	"errors"
	"io"
	"math"
	"net"
	"net/url"
	"os"
	"sort"
	"strconv"
	"strings"
	"time"
)

const updatesRankFeatures = 7
const updatesFeatureVersion = "updates-features-v1"

type updatesRankRollout struct {
	id    string
	basis uint64
}

func parseUpdatesRankRollout(id, basis string) updatesRankRollout {
	n, err := strconv.ParseUint(basis, 10, 16)
	if err != nil || n > 10000 || !nativeCursorID.MatchString(id) {
		return updatesRankRollout{}
	}
	return updatesRankRollout{id: id, basis: n}
}
func (s *server) updatesRankModelFor(owner string) *updatesLinearRankModel {
	rollout := s.updatesModelRollout
	if s.updatesRankModel == nil || rollout.basis == 0 ||
		s.updatesRankPermit != nil && !s.updatesRankPermit.allowed() {
		return nil
	}
	hash := s.digest("updates-rank-rollout-v1", rollout.id, owner)
	if len(hash) < 16 {
		return nil
	}
	n, err := strconv.ParseUint(hash[:16], 16, 64)
	if err != nil || n%10000 >= rollout.basis {
		return nil
	}
	return s.updatesRankModel
}

type updatesLinearRankModel struct {
	Schema     string    `json:"schema"`
	Beneficial []float64 `json:"beneficial"`
	Unwanted   []float64 `json:"unwanted"`
	payloadID  string
	payloadSHA string
}

func loadUpdatesLinearRankModel(path, digest, baselineVersion string) *updatesLinearRankModel {
	if path == "" || len(digest) != 64 {
		return nil
	}
	f, err := os.Open(path)
	if err != nil {
		return nil
	}
	defer f.Close()
	st, err := f.Stat()
	if err != nil || !st.Mode().IsRegular() || st.Size() < 1 || st.Size() > 16384 {
		return nil
	}
	raw, err := io.ReadAll(io.LimitReader(f, 16385))
	if err != nil || len(raw) > 16384 {
		return nil
	}
	sum := sha256.Sum256(raw)
	if hex.EncodeToString(sum[:]) != strings.ToLower(digest) {
		return nil
	}
	var m updatesLinearRankModel
	d := json.NewDecoder(bytes.NewReader(raw))
	d.DisallowUnknownFields()
	if d.Decode(&m) != nil || d.Decode(new(any)) != io.EOF || m.Schema != updatesFeatureVersion ||
		!validUpdatesWeights(m.Beneficial) || !validUpdatesWeights(m.Unwanted) {
		return nil
	}
	m.payloadSHA = hex.EncodeToString(sum[:])
	m.payloadID = "learned-" + strings.TrimPrefix(baselineVersion, "hybrid-") + "-" + m.payloadSHA[:16]
	return &m
}
func validUpdatesWeights(w []float64) bool {
	if len(w) != updatesRankFeatures+1 {
		return false
	}
	for _, v := range w {
		if math.IsNaN(v) || math.IsInf(v, 0) || math.Abs(v) > 20 {
			return false
		}
	}
	return true
}
func updatesPredict(w, v []float64) float64 {
	z := w[0]
	for i, x := range v {
		z += x * w[i+1]
	}
	return 1 / (1 + math.Exp(-z))
}
func (m *updatesLinearRankModel) apply(rows []updatesCandidate, baselineVersion string) string {
	if len(rows) == 0 {
		return baselineVersion
	}
	// Do not mix versions in the same snapshot if any feature record is invalid.
	for _, c := range rows {
		if len(c.features) != updatesRankFeatures {
			return baselineVersion
		}
		for _, v := range c.features {
			if math.IsNaN(v) || math.IsInf(v, 0) || v < 0 || v > 1 {
				return baselineVersion
			}
		}
	}
	for i := range rows {
		c := &rows[i]
		helpful, risk := updatesPredict(m.Beneficial, c.features), updatesPredict(m.Unwanted, c.features)
		// Give the promoted model influence without removing freshness or explicit intent.
		c.score = 0.45*c.score + 7*(helpful-0.85*risk)
	}
	return m.payloadID
}

// This diagnostic emits derived features only against an explicitly designated,
// loopback evaluation clone. It is intentionally not an HTTP endpoint.
func permittedUpdatesEvalDSN(dsn string) bool {
	u, err := url.Parse(dsn)
	if err != nil || !(u.Scheme == "postgres" || u.Scheme == "postgresql") || os.Getenv("ANUXEVE_UPDATES_EVAL") != "isolated" ||
		!strings.HasSuffix(u.Path, "_rank_eval") || u.RawQuery != "" {
		return false
	}
	ip := net.ParseIP(u.Hostname())
	return ip != nil && ip.IsLoopback()
}
func captureUpdatesRank(ctx context.Context, db *sql.DB, dsn string, args []string, out io.Writer) error {
	pair := len(args) == 2 && args[0] == "--pair"
	if pair {
		args = args[1:]
	}
	if !permittedUpdatesEvalDSN(dsn) || len(args) != 1 || !nativeCursorID.MatchString(args[0]) {
		return errors.New("use a designated isolated rank evaluation database and evaluation account")
	}
	start := time.Now()
	photo := os.Getenv("ANUXEVE_UPDATES_PHOTO_SIMILARITY") == "true"
	baselineVersion := updatesRichVersion(photo)
	var model *updatesLinearRankModel
	if pair {
		model = loadUpdatesLinearRankModel(os.Getenv("ANUXEVE_UPDATES_RANK_MODEL"), os.Getenv("ANUXEVE_UPDATES_RANK_SHA256"), baselineVersion)
		if model == nil {
			return errors.New("paired capture requires a valid candidate model and exact digest")
		}
	}
	if photo && !updatesPhotoReady(ctx, db) {
		return errors.New("photo similarity schema unavailable in evaluation database")
	}
	tx, err := db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if pair {
		var cluster string
		if err = tx.QueryRowContext(ctx, "SELECT current_setting('cluster_name')").Scan(&cluster); err != nil {
			return err
		}
		if cluster != "anuxeve-updates-rank-lab" {
			return errors.New("paired capture requires the anuxeve-updates-rank-lab cluster")
		}
	}
	var present bool
	if err = tx.QueryRowContext(ctx, "SELECT EXISTS(SELECT 1 FROM accounts WHERE id=$1)", args[0]).Scan(&present); err != nil {
		return err
	}
	if !present {
		return errors.New("designated evaluation account missing")
	}
	semantics := "{}"
	semanticModel := ""
	if modelID := os.Getenv("ANUXEVE_UPDATES_EVAL_SEMANTIC_MODEL"); nativeCursorID.MatchString(modelID) {
		// Stored vectors only; replay never contacts an inference endpoint.
		service := &server{db: db, updatesEmbedder: &updatesEmbedder{model: modelID}, updatesANNEnabled: os.Getenv("ANUXEVE_UPDATES_ANN_ENABLED") == "true" && updatesANNReady(ctx, db)}
		semanticModel = modelID
		semantics = service.updatesSemanticIDs(ctx, args[0])
	}
	rows, err := loadUpdatesCandidates(ctx, tx, args[0], semantics, semanticModel, os.Getenv("ANUXEVE_UPDATES_GRAPH_ENABLED") == "true", photo)
	if err != nil {
		return err
	}
	if pair {
		return captureUpdatesPair(ctx, tx, args[0], semanticModel, semantics, rows, model, baselineVersion, out)
	}
	model = loadUpdatesLinearRankModel(os.Getenv("ANUXEVE_UPDATES_RANK_MODEL"), os.Getenv("ANUXEVE_UPDATES_RANK_SHA256"), baselineVersion)
	version := baselineVersion
	if model != nil {
		version = model.apply(rows, baselineVersion)
	}
	if semantics != "{}" {
		if err = attachUpdatesDiversityVectors(ctx, tx, args[0], semanticModel, rows); err != nil {
			return err
		}
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	ranking, err := selectUpdatesSlate(ctx, rows, 300)
	if err != nil {
		return err
	}
	sort.Slice(rows, func(i, j int) bool {
		if rows[i].score == rows[j].score {
			return rows[i].seq > rows[j].seq
		}
		return rows[i].score > rows[j].score
	})
	// Include every selected item even when diversity moved it beyond the first 300 retrieval positions.
	features := make(map[string][]float64, len(rows))
	authors := make(map[string]string, len(rows))
	candidates := make([]string, 0, len(rows))
	for _, c := range rows {
		candidates = append(candidates, c.id)
		authors[c.id] = c.author
		features[c.id] = c.features
	}
	return json.NewEncoder(out).Encode(map[string]any{"rankVersion": version, "featureVersion": updatesFeatureVersion,
		"candidates": candidates, "ranking": ranking, "authors": authors, "features": features, "server_ms": time.Since(start).Milliseconds()})
}
