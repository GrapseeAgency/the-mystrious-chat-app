package main

import (
	"crypto/hmac"
	"database/sql"
	"errors"
	"html/template"
	"mime"
	"net/http"
	"net/url"
	"strconv"
	"strings"
	"time"
)

const deletionPagePath = "/legal/account-deletion"
const deletionPageCookie = "__Host-anuxeve-delete"

var deletionPageTemplate = template.Must(template.New("account-deletion").Parse(`<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Request account deletion | Anuxeve</title></head><body><main>
<h1>Request account deletion</h1>
{{if .Received}}<p>Your request was received. Your account has not been deleted yet.</p>
{{else}}
{{if .Message}}<p role="alert">{{.Message}}</p>{{end}}
{{if .Token}}
<p>Enter your Anuxeve sign-in details to confirm ownership. This sends a deletion request. It does not immediately delete your account or cancel a subscription through an app store.</p>
<form action="/legal/account-deletion" method="post">
<input type="hidden" name="request" value="{{.Token}}">
<p><label>Email <input type="email" name="email" autocomplete="username" maxlength="254" required></label></p>
<p><label>Current password <input type="password" name="password" autocomplete="current-password" maxlength="256" required></label></p>
<p><label><input type="checkbox" name="confirm" value="request-account-deletion-v1" required> I want to request deletion of my Anuxeve account.</label></p>
<button type="submit">Submit deletion request</button>
</form>{{end}}{{end}}
<p><a href="/legal">Terms &amp; Policies</a></p>
</main></body></html>`))

func deletionPublicOrigin(raw string) string {
	u, err := url.Parse(raw)
	if err != nil || u.Scheme != "https" || u.Hostname() == "" || u.User != nil ||
		raw != "https://"+u.Host || u.Host != strings.ToLower(u.Host) {
		return ""
	}
	return raw
}

func serveDeletionPage(w http.ResponseWriter, status int, token, message string, received bool) {
	headers := w.Header()
	headers.Set("Content-Type", "text/html; charset=utf-8")
	headers.Set("Cache-Control", "no-store, private")
	headers.Set("Content-Security-Policy", "default-src 'none'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'")
	headers.Set("X-Content-Type-Options", "nosniff")
	headers.Set("Referrer-Policy", "no-referrer")
	headers.Set("X-Robots-Tag", "noindex, nofollow")
	w.WriteHeader(status)
	_ = deletionPageTemplate.Execute(w, struct {
		Token, Message string
		Received       bool
	}{token, message, received})
}

func (s *server) deletionPageToken(r *http.Request, now time.Time) (string, string) {
	cookie, err := r.Cookie(deletionPageCookie)
	if err != nil {
		return "", ""
	}
	p := strings.Split(cookie.Value, ".")
	if len(p) != 3 || !nativeDeletionTokenID(p[0]) {
		return "", ""
	}
	expires, err := strconv.ParseInt(p[1], 10, 64)
	if err != nil || expires <= now.Unix() || expires > now.Add(10*time.Minute).Unix() ||
		!hmac.Equal([]byte(p[2]), []byte(s.digest("anuxeve-deletion-page-v1", s.accountDeletionOrigin, p[0], p[1]))) {
		return "", ""
	}
	return cookie.Value, p[0]
}

func nativeDeletionTokenID(id string) bool {
	return len(id) == 48 && challengeRE.MatchString(id)
}

func (s *server) publicAccountDeletion(w http.ResponseWriter, r *http.Request) error {
	if !s.accountDeletionIntake || s.accountDeletionOrigin == "" ||
		"https://"+r.Host != s.accountDeletionOrigin {
		serveDeletionPage(w, http.StatusNotFound, "", "This request page is unavailable.", false)
		return nil
	}
	now := time.Now()
	token, operation := s.deletionPageToken(r, now)
	if r.Method == http.MethodGet || r.Method == http.MethodHead {
		// HEAD never issues a browser token.
		if r.Method == http.MethodGet && token == "" {
			id, err := randomHex(24)
			if err != nil {
				return err
			}
			until := strconv.FormatInt(now.Add(10*time.Minute).Unix(), 10)
			token = id + "." + until + "." + s.digest("anuxeve-deletion-page-v1", s.accountDeletionOrigin, id, until)
			http.SetCookie(w, &http.Cookie{Name: deletionPageCookie, Value: token, Path: "/",
				MaxAge: 600, Secure: true, HttpOnly: true, SameSite: http.SameSiteStrictMode})
		}
		serveDeletionPage(w, http.StatusOK, token, "", false)
		return nil
	}

	origin := r.Header.Values("Origin")
	mediaType, _, err := mime.ParseMediaType(r.Header.Get("Content-Type"))
	if len(origin) != 1 || origin[0] != s.accountDeletionOrigin || token == "" ||
		err != nil || mediaType != "application/x-www-form-urlencoded" {
		serveDeletionPage(w, http.StatusForbidden, "", "Open the request page again before submitting.", false)
		return nil
	}
	r.Body = http.MaxBytesReader(w, r.Body, 4096)
	if err = r.ParseForm(); err != nil || r.URL.RawQuery != "" ||
		len(r.PostForm) != 4 || len(r.PostForm["request"]) != 1 || len(r.PostForm["email"]) != 1 ||
		len(r.PostForm["password"]) != 1 || len(r.PostForm["confirm"]) != 1 ||
		!hmac.Equal([]byte(r.PostForm.Get("request")), []byte(token)) ||
		r.PostForm.Get("confirm") != "request-account-deletion-v1" {
		serveDeletionPage(w, http.StatusBadRequest, token, "Confirm the request and enter your sign-in details.", false)
		return nil
	}
	email, password := emailValue(r.PostForm.Get("email")), r.PostForm.Get("password")
	if email == "" || !validPassword(password) {
		serveDeletionPage(w, http.StatusBadRequest, token, "Enter a valid email and your current password.", false)
		return nil
	}
	ctx := r.Context()
	var table bool
	if err = s.db.QueryRowContext(ctx, deletionTablePresent).Scan(&table); err != nil {
		return err
	}
	if !table {
		serveDeletionPage(w, http.StatusServiceUnavailable, "", "Deletion requests are unavailable right now.", false)
		return nil
	}
	for _, limit := range []struct {
		key, scope string
		max        int
		window     time.Duration
	}{
		{"web-deletion-global", "all", 60, time.Minute},
		{"login-email", email, 5, time.Hour},
	} {
		wait, err := s.throttleRemaining(ctx, limit.key, limit.scope, limit.max, limit.window)
		if err != nil {
			return err
		}
		if wait > 0 {
			w.Header().Set("Retry-After", strconv.FormatInt(wait, 10))
			serveDeletionPage(w, http.StatusTooManyRequests, token, "Too many attempts. Try again later.", false)
			return nil
		}
	}
	var owner, observed string
	err = s.db.QueryRowContext(ctx, "SELECT id,password_hash FROM accounts WHERE email=$1", email).Scan(&owner, &observed)
	if err != nil && !errors.Is(err, sql.ErrNoRows) {
		return err
	}
	matches, err := s.verify(ctx, password, observed)
	if err != nil {
		return err
	}
	denied := "Couldn’t confirm your sign-in details. Check them and try again."
	if !matches || owner == "" {
		serveDeletionPage(w, http.StatusForbidden, token, denied, false)
		return nil
	}
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	var current string
	err = tx.QueryRowContext(ctx, "SELECT password_hash FROM accounts WHERE id=$1 AND email=$2 FOR UPDATE", owner, email).Scan(&current)
	if errors.Is(err, sql.ErrNoRows) || (err == nil && current != observed) {
		serveDeletionPage(w, http.StatusForbidden, token, denied, false)
		return nil
	}
	if err != nil {
		return err
	}
	// Both surfaces share the same owner-scoped queue. A password-verified
	// retry confirms the original request instead of enqueuing another.
	if err = enqueueDeletionRequest(ctx, tx, owner, operation); err != nil {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	http.SetCookie(w, &http.Cookie{Name: deletionPageCookie, Path: "/", MaxAge: -1,
		Secure: true, HttpOnly: true, SameSite: http.SameSiteStrictMode})
	serveDeletionPage(w, http.StatusOK, "", "", true)
	return nil
}
