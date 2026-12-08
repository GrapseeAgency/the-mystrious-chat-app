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
	"strings"
	"time"
)

const updatesRankFeatures = 7
const updatesFeatureVersion = "updates-features-v1"

type updatesLinearRankModel struct {
	Schema     string    `json:"schema"`
	Beneficial []float64 `json:"beneficial"`
	Unwanted   []float64 `json:"unwanted"`
	payloadID  string
}

func loadUpdatesLinearRankModel(path, digest string) *updatesLinearRankModel {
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
	m.payloadID = "learned-" + hex.EncodeToString(sum[:])[:16]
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
func (m *updatesLinearRankModel) apply(rows []updatesCandidate) string {
	if len(rows) == 0 {
		return updatesRankVersion
	}
	// Do not mix versions in the same snapshot if any feature record is invalid.
	for _, c := range rows {
		if len(c.features) != updatesRankFeatures {
			return updatesRankVersion
		}
		for _, v := range c.features {
			if math.IsNaN(v) || math.IsInf(v, 0) || v < 0 || v > 1 {
				return updatesRankVersion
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
	if !permittedUpdatesEvalDSN(dsn) || len(args) != 1 || !nativeCursorID.MatchString(args[0]) {
		return errors.New("use a designated isolated rank evaluation database and evaluation account")
	}
	start := time.Now()
	tx, err := db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return err
	}
	defer tx.Rollback()
	var present bool
	if err = tx.QueryRowContext(ctx, "SELECT EXISTS(SELECT 1 FROM accounts WHERE id=$1)", args[0]).Scan(&present); err != nil {
		return err
	}
	if !present {
		return errors.New("designated evaluation account missing")
	}
	semantics := "{}"
	if modelID := os.Getenv("ANUXEVE_UPDATES_EVAL_SEMANTIC_MODEL"); nativeCursorID.MatchString(modelID) {
		// Stored vectors only; replay never contacts an inference endpoint.
		service := &server{db: db, updatesEmbedder: &updatesEmbedder{model: modelID}}
		semantics = service.updatesSemanticIDs(ctx, args[0])
	}
	rows, err := loadUpdatesCandidates(ctx, tx, args[0], semantics)
	if err != nil {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	model := loadUpdatesLinearRankModel(os.Getenv("ANUXEVE_UPDATES_RANK_MODEL"), os.Getenv("ANUXEVE_UPDATES_RANK_SHA256"))
	version := updatesRankVersion
	if model != nil {
		version = model.apply(rows)
	}
	ranking := selectUpdatesSlate(rows, 300)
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
