package main

import (
	"context"
	"crypto"
	"crypto/rsa"
	"crypto/sha256"
	"encoding/base64"
	"encoding/json"
	"math/big"
	"net/http"
	"net/url"
	"regexp"
	"strconv"
	"strings"
	"sync"
	"time"
)

const googlePlayEventKeys = "https://www.googleapis.com/oauth2/v3/certs"

var (
	playEventSubject = regexp.MustCompile(`^[0-9]{10,32}$`)
	playEventKeyID   = regexp.MustCompile(`^[A-Za-z0-9_-]{1,128}$`)
	playEventPath    = regexp.MustCompile(`^projects/[A-Za-z0-9_-]{1,140}/subscriptions/[A-Za-z0-9._~-]{1,180}$`)
	playEventID      = regexp.MustCompile(`^[0-9]{1,40}$`)
)

type playEventConfig struct {
	Audience     string `json:"audience"`
	Email        string `json:"serviceAccountEmail"`
	Subject      string `json:"serviceAccountSubject"`
	Subscription string `json:"subscription"`
}

type playEventIdentity struct {
	config playEventConfig
	client *http.Client
	mu     sync.Mutex
	keys   map[string]*rsa.PublicKey
	until  time.Time
	probe  time.Time
}

func newPlayEventIdentity(config playEventConfig) (*playEventIdentity, error) {
	address, err := url.Parse(config.Audience)
	if err != nil || len(config.Audience) > 1024 || address.Scheme != "https" || address.Hostname() == "" ||
		address.User != nil || address.Fragment != "" || address.RawQuery != "" ||
		config.Email == "" || emailValue(config.Email) != config.Email ||
		!playEventSubject.MatchString(config.Subject) || !playEventPath.MatchString(config.Subscription) {
		return nil, errStoreObservation
	}
	return &playEventIdentity{
		config: config,
		client: &http.Client{
			Timeout: 4 * time.Second,
			CheckRedirect: func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse },
		},
	}, nil
}

// A key-id miss may be rotation or unauthenticated noise. Cap key refresh
// attempts and never use material from a token-selected URL or embedded JWK.
func (g *playEventIdentity) signingKey(ctx context.Context, id string) (*rsa.PublicKey, error) {
	g.mu.Lock()
	defer g.mu.Unlock()
	now := time.Now()
	if now.Before(g.until) && g.keys[id] != nil {
		return g.keys[id], nil
	}
	if now.Before(g.probe) {
		if !now.Before(g.until) {
			return nil, errPlayUnavailable
		}
		return nil, errPlayUnverified
	}
	g.probe = now.Add(20 * time.Second)
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, googlePlayEventKeys, nil)
	if err != nil {
		return nil, errPlayUnavailable
	}
	req.Header.Set("Accept", "application/json")
	res, err := g.client.Do(req)
	if err != nil {
		return nil, errPlayUnavailable
	}
	defer res.Body.Close()
	var reply struct {
		Keys []struct {
			ID        string `json:"kid"`
			Type      string `json:"kty"`
			Algorithm string `json:"alg"`
			Use       string `json:"use"`
			Modulus   string `json:"n"`
			Exponent  string `json:"e"`
		} `json:"keys"`
	}
	if res.StatusCode != http.StatusOK || !playDecode(res.Body, 64<<10, &reply) ||
		len(reply.Keys) == 0 || len(reply.Keys) > 32 {
		return nil, errPlayUnavailable
	}
	keys := make(map[string]*rsa.PublicKey)
	for _, row := range reply.Keys {
		if row.Type != "RSA" || row.Algorithm != "RS256" || row.Use != "sig" || !playEventKeyID.MatchString(row.ID) {
			continue
		}
		nb, e1 := base64.RawURLEncoding.Strict().DecodeString(row.Modulus)
		eb, e2 := base64.RawURLEncoding.Strict().DecodeString(row.Exponent)
		if e1 != nil || e2 != nil || len(nb) < 256 || len(nb) > 1024 || len(eb) == 0 || len(eb) > 4 ||
			keys[row.ID] != nil {
			return nil, errPlayUnavailable
		}
		n := new(big.Int).SetBytes(nb)
		e := new(big.Int).SetBytes(eb).Int64()
		if n.BitLen() < 2048 || n.Bit(0) != 1 || e < 3 || e > 1<<31-1 || e&1 == 0 {
			return nil, errPlayUnavailable
		}
		keys[row.ID] = &rsa.PublicKey{N: n, E: int(e)}
	}
	if len(keys) == 0 {
		return nil, errPlayUnavailable
	}
	ttl := 60 * time.Second
	for _, part := range strings.Split(res.Header.Get("Cache-Control"), ",") {
		value, found := strings.CutPrefix(strings.TrimSpace(part), "max-age=")
		if seconds, err := strconv.Atoi(value); found && err == nil && seconds >= 0 {
			ttl = time.Duration(min(seconds, 3600)) * time.Second
		}
	}
	g.keys, g.until = keys, now.Add(ttl)
	if key := keys[id]; key != nil {
		return key, nil
	}
	return nil, errPlayUnverified
}

func (g *playEventIdentity) authenticate(ctx context.Context, authorization string, now time.Time) error {
	token, ok := strings.CutPrefix(authorization, "Bearer ")
	if !ok || len(token) < 100 || len(token) > 8192 {
		return errPlayUnverified
	}
	parts := strings.Split(token, ".")
	if len(parts) != 3 {
		return errPlayUnverified
	}
	headerBytes, e1 := base64.RawURLEncoding.Strict().DecodeString(parts[0])
	payload, e2 := base64.RawURLEncoding.Strict().DecodeString(parts[1])
	signature, e3 := base64.RawURLEncoding.Strict().DecodeString(parts[2])
	var header struct {
		Algorithm string          `json:"alg"`
		Key       string          `json:"kid"`
		Critical  json.RawMessage `json:"crit"`
	}
	if e1 != nil || e2 != nil || e3 != nil || json.Unmarshal(headerBytes, &header) != nil ||
		header.Algorithm != "RS256" || !playEventKeyID.MatchString(header.Key) || len(header.Critical) != 0 {
		return errPlayUnverified
	}
	var claims struct {
		Issuer        string `json:"iss"`
		Audience      string `json:"aud"`
		Subject       string `json:"sub"`
		Email         string `json:"email"`
		EmailVerified bool   `json:"email_verified"`
		Issued        int64  `json:"iat"`
		Expires       int64  `json:"exp"`
	}
	if json.Unmarshal(payload, &claims) != nil ||
		!oneOf(claims.Issuer, "accounts.google.com", "https://accounts.google.com") ||
		claims.Audience != g.config.Audience || claims.Subject != g.config.Subject ||
		claims.Email != g.config.Email || !claims.EmailVerified || claims.Issued < now.Add(-65*time.Minute).Unix() ||
		claims.Issued > now.Add(time.Minute).Unix() || claims.Expires <= now.Unix() ||
		claims.Expires <= claims.Issued || claims.Expires-claims.Issued > 3700 {
		return errPlayUnverified
	}
	key, err := g.signingKey(ctx, header.Key)
	if err != nil {
		return err
	}
	hash := sha256.Sum256([]byte(parts[0] + "." + parts[1]))
	if rsa.VerifyPKCS1v15(key, crypto.SHA256, hash[:], signature) != nil {
		return errPlayUnverified
	}
	return nil
}
