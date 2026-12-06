package main

import (
	"database/sql"
	"errors"
	"net/http"
	"net/url"
	"regexp"
	"strconv"
	"strings"
	"time"
)

var spotifyProfileTrackID = regexp.MustCompile(`^[A-Za-z0-9]{22}$`)
var youtubeProfileVideoID = regexp.MustCompile(`^[A-Za-z0-9_-]{11}$`)

type profileTrackLink struct {
	Provider string `json:"provider"`
	ID       string `json:"id"`
}

func (l profileTrackLink) valid() bool {
	return l.Provider == "spotify" && spotifyProfileTrackID.MatchString(l.ID) ||
		l.Provider == "youtube" && youtubeProfileVideoID.MatchString(l.ID)
}

// Never dereference submitted URLs. Store only a provider and an opaque ID;
// this strips share trackers and makes clients construct a fixed HTTPS URL.
func parseProfileTrackLink(raw string) (profileTrackLink, bool) {
	if len(raw) == 0 || len(raw) > 2048 {
		return profileTrackLink{}, false
	}
	u, err := url.Parse(strings.TrimSpace(raw))
	if err != nil || u.Scheme != "https" || u.Opaque != "" || u.User != nil || u.RawPath != "" {
		return profileTrackLink{}, false
	}
	query, err := url.ParseQuery(u.RawQuery)
	if err != nil {
		return profileTrackLink{}, false
	}
	parts := strings.Split(strings.TrimPrefix(u.Path, "/"), "/")
	var link profileTrackLink
	switch strings.ToLower(u.Host) {
	case "open.spotify.com":
		if len(parts) == 3 && regexpSpotifyLocale.MatchString(parts[0]) {
			parts = parts[1:]
		}
		if len(parts) == 2 && parts[0] == "track" {
			link = profileTrackLink{"spotify", parts[1]}
		}
	case "www.youtube.com", "youtube.com", "m.youtube.com", "music.youtube.com":
		if u.Path == "/watch" && len(query["v"]) == 1 {
			link = profileTrackLink{"youtube", query.Get("v")}
		}
	case "youtu.be":
		if len(parts) == 1 {
			link = profileTrackLink{"youtube", parts[0]}
		}
	}
	return link, link.valid()
}

var regexpSpotifyLocale = regexp.MustCompile(`^intl-[a-z]{2}(?:-[A-Za-z]{2})?$`)

func (s *server) nativeProfileTrack(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	viewer, err := s.actor(r)
	if err != nil {
		return err
	}
	subject, ctx := r.PathValue("subject"), r.Context()
	if !nativeCursorID.MatchString(subject) {
		return fail(404, "Profile track unavailable.")
	}
	own, write := viewer == subject, r.Method == http.MethodPatch
	if write && !own {
		return fail(403, "Only the profile owner can change its track.")
	}

	var desired profileTrackLink
	var wanted string
	var expected *int64
	var operation string
	if write {
		var b struct {
			UserID     string  `json:"userId"`
			URL        *string `json:"url"`
			Visibility string  `json:"visibility"`
			Revision   *int64  `json:"expectedRevision"`
			Operation string  `json:"operationId"`
		}
		if err := decode(w, r, &b); err != nil {
			return err
		}
		if b.UserID != viewer || b.URL == nil || b.Revision == nil || *b.Revision < 0 ||
			*b.Revision >= 1<<62 || !connectionOperationID.MatchString(b.Operation) || !oneOf(b.Visibility, "private", "connections") {
			return fail(400, "Review the track and its audience before saving.")
		}
		wanted, expected, operation = b.Visibility, b.Revision, b.Operation
		if strings.TrimSpace(*b.URL) == "" {
			wanted = "private"
		} else {
			var ok bool
			desired, ok = parseProfileTrackLink(*b.URL)
			if !ok {
				return fail(400, "Use a Spotify track or YouTube video HTTPS link.")
			}
		}
	}

	var opts *sql.TxOptions
	if !write {
		opts = &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead}
	}
	tx, err := s.db.BeginTx(ctx, opts)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if write {
		if err := lockAccounts(ctx, tx, viewer); err != nil {
			return err
		}
	}
	if err := validSession(ctx, tx, r, viewer); err != nil {
		return err
	}
	var connectionRevision int64
	if !own {
		low, high, err := pair(viewer, subject)
		if err != nil {
			return err
		}
		c, err := getConnection(ctx, tx, low, high)
		if err != nil {
			return err
		}
		denied, err := blocked(ctx, tx, viewer, subject)
		if err != nil {
			return err
		}
		if denied || c.State != "accepted" {
			return fail(404, "Profile track unavailable.")
		}
		connectionRevision = c.Revision
	}

	var available bool
	if err := tx.QueryRowContext(ctx, "SELECT to_regclass('native_profile_track_links') IS NOT NULL").Scan(&available); err != nil {
		return err
	}
	if !available {
		return fail(404, "Profile tracks are unavailable.")
	}
	tier, err := membershipAt(ctx, tx, subject)
	if err != nil {
		return err
	}
	visibility := "private"
	var revision int64
	var current profileTrackLink
	err = tx.QueryRowContext(ctx, "SELECT provider,content_id,visibility,revision FROM native_profile_track_links WHERE account_id=$1", subject).
		Scan(&current.Provider, &current.ID, &visibility, &revision)
	if err != nil && !errors.Is(err, sql.ErrNoRows) {
		return err
	}
	if write {
		if *expected != revision {
			return fail(409, "Your profile track changed elsewhere. Review the current track before saving.")
		}
		if !tier.Premium && desired.valid() && (desired != current || wanted == "connections") {
			return fail(403, "Adding or sharing a profile track requires Pro, Elite or Legacy.")
		}
		if desired != current || wanted != visibility {
			current, visibility, revision = desired, wanted, revision+1
			if _, err := tx.ExecContext(ctx, `INSERT INTO native_profile_track_links(account_id,provider,content_id,visibility,revision)
				VALUES($1,$2,$3,$4,$5) ON CONFLICT(account_id) DO UPDATE SET
				provider=excluded.provider,content_id=excluded.content_id,visibility=excluded.visibility,revision=excluded.revision`,
				subject, current.Provider, current.ID, visibility, revision); err != nil {
				return err
			}
			if _, err := tx.ExecContext(ctx, "INSERT INTO account_events(account_id) VALUES($1)", subject); err != nil {
				return err
			}
		}
	}

	var track *profileTrackLink
	if current.valid() {
		track = &current
	}
	deadline := time.Time{}
	if !own {
		if !tier.Premium || visibility != "connections" || track == nil {
			return fail(404, "Profile track unavailable.")
		}
		deadline, err = nativePaidBenefitUntil(ctx, tx, subject, false)
		if err != nil {
			return err
		}
	}
	response := map[string]any{"trackVersion": 1, "viewerId": viewer, "subjectId": subject, "track": track}
	if !own {
		response["visibilityReceipt"] = s.digest("native-profile-track-visibility-v1", viewer,
			hashToken(bearer(r)), subject, strconv.FormatInt(connectionRevision, 10),
			strconv.FormatInt(revision, 10), current.Provider, current.ID)
	}
	if write {
		response["operationId"] = operation
	}
	if own {
		response["settings"] = map[string]any{"visibility": visibility, "revision": revision, "canLink": tier.Premium}
	}
	if err := tx.Commit(); err != nil {
		return err
	}
	if !own {
		remaining := time.Until(deadline).Milliseconds()
		if remaining <= 0 {
			return fail(404, "Profile track unavailable.")
		}
		response["displayForMillis"] = remaining
	}
	respond(w, 200, response)
	return nil
}
