package main

import (
	"bytes"
	"crypto/sha256"
	"crypto/subtle"
	"encoding/hex"
	"encoding/json"
	"errors"
	"html/template"
	"io"
	"net/http"
	"net/url"
	"os"
	"regexp"
	"strings"
	"syscall"
	"time"
	"unicode"
	"unicode/utf8"
)

type nativeLegalDocument struct {
	Body   string `json:"body"`
	Digest string `json:"sha256"`
}

type nativeLegalRelease struct {
	State         string                         `json:"state"`
	Revision      string                         `json:"revision"`
	EffectiveDate string                         `json:"effectiveDate"`
	ApprovalRef   string                         `json:"approvalRef"`
	Documents     map[string]nativeLegalDocument `json:"documents"`
}

var nativeLegalRevision = regexp.MustCompile(`^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$`)

var nativeLegalTitles = map[string]string{
	"terms": "Terms of Use", "privacy": "Privacy Policy",
	"community": "Community Guidelines", "subscriptions": "Subscription Terms",
}

var nativeLegalOrder = []string{"terms", "privacy", "community", "subscriptions"}

func nativeLegalExactObject(raw []byte, expected ...string) (map[string]json.RawMessage, bool) {
	decoder := json.NewDecoder(bytes.NewReader(raw))
	first, err := decoder.Token()
	if err != nil || first != json.Delim('{') {
		return nil, false
	}
	fields := make(map[string]json.RawMessage)
	for decoder.More() {
		token, err := decoder.Token()
		key, isString := token.(string)
		if err != nil || !isString || fields[key] != nil {
			return nil, false
		}
		var value json.RawMessage
		if decoder.Decode(&value) != nil {
			return nil, false
		}
		fields[key] = value
	}
	last, err := decoder.Token()
	if err != nil || last != json.Delim('}') || decoder.Decode(new(any)) != io.EOF {
		return nil, false
	}
	if len(expected) > 0 {
		if len(fields) != len(expected) {
			return nil, false
		}
		for _, key := range expected {
			if fields[key] == nil {
				return nil, false
			}
		}
	}
	return fields, true
}

const (
	nativeLegalManifestPath = "ANUXEVE_APPROVED_POLICY_FILE"
	nativeLegalManifestSHA  = "ANUXEVE_APPROVED_POLICY_SHA256"
)

var nativeLegalReleaseDigest = regexp.MustCompile(`^[a-f0-9]{64}$`)
var errNativeLegalApprovalMissing = errors.New("policy_release_approval_missing")
var errNativeLegalApprovalMismatch = errors.New("policy_release_approval_digest_mismatch")
var errNativeLegalManifestInvalid = errors.New("policy_release_manifest_unavailable_or_invalid")
var errNativeLegalEffectiveDatePending = errors.New("policy_release_effective_date_pending")

func loadConfiguredNativeLegalRelease(now time.Time) (*nativeLegalRelease, error) {
	return loadNativeLegalRelease(os.Getenv(nativeLegalManifestPath), os.Getenv(nativeLegalManifestSHA), now)
}

func loadNativeLegalRelease(path, expectedDigest string, now time.Time) (*nativeLegalRelease, error) {
	release, effective, err := inspectNativeLegalRelease(path, expectedDigest)
	if err != nil || release == nil {
		return nil, err
	}
	if effective.After(now.UTC()) {
		return nil, errNativeLegalEffectiveDatePending
	}
	return release, nil
}

// Validate pinned release bytes without granting permission to serve them.
// Only the serving loader can return a release for the current clock.
func inspectNativeLegalRelease(path, expectedDigest string) (*nativeLegalRelease, time.Time, error) {
	if path == "" && expectedDigest == "" {
		return nil, time.Time{}, nil
	}
	if path == "" || !nativeLegalReleaseDigest.MatchString(expectedDigest) {
		return nil, time.Time{}, errNativeLegalApprovalMissing
	}
	const limit = 512 << 10
	bad := errNativeLegalManifestInvalid
	info, err := os.Stat(path)
	if err != nil || !info.Mode().IsRegular() || info.Size() > limit || info.Size() == 0 {
		return nil, time.Time{}, bad
	}
	f, err := os.OpenFile(path, os.O_RDONLY|syscall.O_NONBLOCK, 0)
	if err != nil {
		return nil, time.Time{}, bad
	}
	defer f.Close()
	current, err := f.Stat()
	if err != nil || !current.Mode().IsRegular() || !os.SameFile(info, current) {
		return nil, time.Time{}, bad
	}
	raw, err := io.ReadAll(io.LimitReader(f, limit+1))
	final, statErr := f.Stat()
	if err != nil || statErr != nil || len(raw) > limit || int64(len(raw)) != current.Size() || !utf8.Valid(raw) ||
		final.Size() != current.Size() || !final.ModTime().Equal(current.ModTime()) {
		return nil, time.Time{}, bad
	}
	// A manifest cannot approve itself by claiming state=approved and
	// supplying hashes of its own documents. Pin the exact reviewed bytes.
	digest := sha256.Sum256(raw)
	if subtle.ConstantTimeCompare([]byte(hex.EncodeToString(digest[:])), []byte(expectedDigest)) != 1 {
		return nil, time.Time{}, errNativeLegalApprovalMismatch
	}
	root, ok := nativeLegalExactObject(raw, "state", "revision", "effectiveDate", "approvalRef", "documents")
	if !ok {
		return nil, time.Time{}, bad
	}
	documents, ok := nativeLegalExactObject(root["documents"])
	if !ok || len(documents) < 2 || len(documents) > len(nativeLegalTitles) {
		return nil, time.Time{}, bad
	}
	for _, rawDoc := range documents {
		if _, ok := nativeLegalExactObject(rawDoc, "body", "sha256"); !ok {
			return nil, time.Time{}, bad
		}
	}
	var release nativeLegalRelease
	if json.Unmarshal(raw, &release) != nil || release.State != "approved" ||
		!nativeLegalRevision.MatchString(release.Revision) || !nativeLegalRevision.MatchString(release.ApprovalRef) {
		return nil, time.Time{}, bad
	}
	date, err := time.Parse(time.DateOnly, release.EffectiveDate)
	if err != nil || date.Year() < 2000 {
		return nil, time.Time{}, bad
	}
	if _, ok := release.Documents["terms"]; !ok {
		return nil, time.Time{}, bad
	}
	if _, ok := release.Documents["privacy"]; !ok {
		return nil, time.Time{}, bad
	}
	for id, doc := range release.Documents {
		if _, ok := nativeLegalTitles[id]; !ok || len(doc.Body) > 96<<10 ||
			strings.TrimSpace(doc.Body) == "" || strings.ContainsRune(doc.Body, unicode.ReplacementChar) ||
			strings.IndexFunc(doc.Body, func(r rune) bool {
				return unicode.IsControl(r) && r != '\n' && r != '\r' && r != '\t'
			}) >= 0 {
			return nil, time.Time{}, bad
		}
		digest := sha256.Sum256([]byte(doc.Body))
		if hex.EncodeToString(digest[:]) != doc.Digest {
			return nil, time.Time{}, bad
		}
	}
	return &release, date, nil
}

// Binding covers the exact consumer-facing policy text, not an internal approval identifier.
func (r *nativeLegalRelease) checkoutPolicyVersion() string {
	if r == nil { return "" }
	terms, privacy, subscriptions := r.Documents["terms"], r.Documents["privacy"], r.Documents["subscriptions"]
	if terms.Digest == "" || privacy.Digest == "" || subscriptions.Digest == "" { return "" }
	digest := sha256.Sum256([]byte(strings.Join([]string{r.Revision, r.EffectiveDate, terms.Digest, privacy.Digest, subscriptions.Digest}, "\x00")))
	return hex.EncodeToString(digest[:])
}

// The public link fingerprint deliberately excludes private approval metadata.
func (r *nativeLegalRelease) publicPolicyVersion() string {
	parts := []string{"anuxeve-public-policy-v1", r.Revision, r.EffectiveDate}
	for _, id := range nativeLegalOrder {
		parts = append(parts, id, r.Documents[id].Digest)
	}
	digest := sha256.Sum256([]byte(strings.Join(parts, "\x00")))
	return hex.EncodeToString(digest[:])
}

func legalPolicyLinkScope(rawQuery string, release *nativeLegalRelease) (string, string, bool) {
	values, err := url.ParseQuery(rawQuery)
	if err != nil {
		return "", "", false
	}
	public, checkout := values["release"], values["checkout"]
	if len(public)+len(checkout) > 1 {
		return "", "", false
	}
	if len(checkout) == 1 {
		version := release.checkoutPolicyVersion()
		return "checkout", version, version != "" && checkout[0] == version
	}
	version := release.publicPolicyVersion()
	return "release", version, len(public) == 0 || public[0] == version
}

type nativeLegalPage struct {
	Title, Revision, EffectiveDate, Body, BackLink string
	Available                            bool
	Links                                []nativeLegalLink
}
type nativeLegalLink struct{ Path, Title string }

var nativeLegalTemplate = template.Must(template.New("legal").Parse(`<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{{.Title}} · Anuxeve</title>
<style>body{font:1rem/1.6 system-ui,sans-serif;margin:2rem auto;max-width:44rem;padding:0 1.2rem}article{white-space:pre-wrap;overflow-wrap:anywhere}li{margin:.5rem 0}a{color:inherit}h1{line-height:1.2}:root{color-scheme:light dark}</style>
<main><h1>{{.Title}}</h1>
{{if .Available}}<p>Revision {{.Revision}} · Effective {{.EffectiveDate}}</p>
{{if .Body}}<article>{{.Body}}</article><p><a href="{{.BackLink}}">Terms &amp; Policies</a></p>{{else}}<ul>{{range .Links}}<li><a href="{{.Path}}">{{.Title}}</a></li>{{end}}</ul>{{end}}
{{else}}<p>No approved document is available at this address.</p>{{end}}</main></html>`))

func (s *server) nativeLegalPage(w http.ResponseWriter, r *http.Request) error {
	// Public documents do not use cookies, credentials, identifiers or a database.
	page := nativeLegalPage{Title: "Terms & Policies"}
	status := http.StatusNotFound
	var policyScope, policyVersion string
	if release := s.legal; release != nil {
		scope, version, matches := legalPolicyLinkScope(r.URL.RawQuery, release)
		if matches {
			policyScope, policyVersion = scope, version
			query := "?" + scope + "=" + version
			eligible := func(id string) bool {
				_, present := release.Documents[id]
				return present && (scope != "checkout" || oneOf(id, "terms", "privacy", "subscriptions"))
			}
			page.Revision, page.EffectiveDate = release.Revision, release.EffectiveDate
			page.BackLink = "../legal" + query
			if id := r.PathValue("document"); id != "" {
				if eligible(id) {
					page.Title, page.Body, page.Available = nativeLegalTitles[id], release.Documents[id].Body, true
				}
			} else {
				page.Available = true
				for _, id := range nativeLegalOrder {
					if eligible(id) {
						page.Links = append(page.Links, nativeLegalLink{"legal/" + id + query, nativeLegalTitles[id]})
					}
				}
			}
		}
	}
	if page.Available {
		status = http.StatusOK
		w.Header().Set("X-Anuxeve-Policy-Scope", policyScope)
		w.Header().Set("X-Anuxeve-Policy-Version", policyVersion)
	}
	w.Header().Set("Content-Type", "text/html; charset=utf-8")
	w.Header().Set("Cache-Control", "no-store")
	w.Header().Set("X-Content-Type-Options", "nosniff")
	w.Header().Set("Referrer-Policy", "no-referrer")
	w.Header().Set("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'")
	w.WriteHeader(status)
	if r.Method != http.MethodHead {
		_ = nativeLegalTemplate.Execute(w, page)
	}
	return nil
}
