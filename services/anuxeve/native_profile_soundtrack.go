package main

import (
	"context"
	"crypto/hmac"
	"database/sql"
	"encoding/json"
	"errors"
	"net/http"
	"regexp"
	"strconv"
	"strings"
	"time"
)

var profileSoundtrackAssetRE = regexp.MustCompile(`^[0-9a-f]{32}$`)

type profileSoundtrackState struct {
	Asset      *string
	DurationMS *int
	Visibility string
	Revision   int64
}

func readProfileSoundtrack(ctx context.Context, tx *sql.Tx, subject string) (profileSoundtrackState, error) {
	state := profileSoundtrackState{Visibility: "private"}
	var available bool
	if err := tx.QueryRowContext(ctx, "SELECT to_regclass('native_profile_soundtracks') IS NOT NULL").Scan(&available); err != nil {
		return state, err
	}
	if !available {
		return state, fail(404, "Custom profile soundtracks are unavailable.")
	}
	err := tx.QueryRowContext(ctx, "SELECT asset_id,duration_ms,visibility,revision FROM native_profile_soundtracks WHERE account_id=$1", subject).
		Scan(&state.Asset, &state.DurationMS, &state.Visibility, &state.Revision)
	if errors.Is(err, sql.ErrNoRows) {
		err = nil
	}
	return state, err
}

func (s *server) nativeProfileSoundtrack(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	viewer, err := s.actor(r)
	if err != nil { return err }
	subject, ctx := r.PathValue("subject"), r.Context()
	if !nativeCursorID.MatchString(subject) { return fail(404, "Profile soundtrack unavailable.") }
	write := r.Method == http.MethodPatch
	if write && viewer != subject { return fail(403, "Only the owner can change a profile soundtrack.") }
	var options *sql.TxOptions
	if !write { options = &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead} }
	tx, err := s.db.BeginTx(ctx, options)
	if err != nil { return err }
	defer tx.Rollback()
	if write {
		if err = lockAccounts(ctx, tx, viewer); err != nil { return err }
	}
	if err = validSession(ctx, tx, r, viewer); err != nil { return err }
	if err = expressionAudience(ctx, tx, viewer, subject); err != nil { return err }
	tier, err := membershipAt(ctx, tx, subject)
	if err != nil { return err }
	state, err := readProfileSoundtrack(ctx, tx, subject)
	if err != nil { return err }
	if write {
		var b struct {
			UserID string `json:"userId"`
			File json.RawMessage `json:"filePath"`
			Visibility string `json:"visibility"`
			Revision *int64 `json:"expectedRevision"`
		}
		if err = decode(w, r, &b); err != nil { return err }
		if b.UserID != viewer { return fail(403, "Account mismatch.") }
		if !oneOf(b.Visibility, "private", "connections") || b.Revision == nil || *b.Revision < 0 || len(b.File) == 0 {
			return fail(400, "Choose a file or remove it, and include the current revision.")
		}
		var file *string
		if json.Unmarshal(b.File, &file) != nil { return fail(400, "Choose a staged WAV file.") }
		var asset *string
		if file != nil {
			if !tier.Premium { return fail(403, "Custom profile audio requires Pro, Elite or Legacy membership.") }
			raw := strings.TrimPrefix(*file, "/api/uploads/")
			if !nativeMediaRE.MatchString(raw) || !strings.HasSuffix(raw, ".wav") {
				return fail(400, "Choose an owned WAV file.")
			}
			id := strings.TrimSuffix(raw, ".wav")
			asset = &id
		} else {
			// Removal clears the sharing choice as well as the media bytes.
			b.Visibility = "private"
		}
		sameAsset := (asset == nil && state.Asset == nil) ||
			(asset != nil && state.Asset != nil && *asset == *state.Asset)
		if !sameAsset || b.Visibility != state.Visibility {
			if *b.Revision != state.Revision { return fail(409, "The soundtrack changed. Refresh and retry.") }
			var clean []byte
			var duration *int
			if asset != nil {
				if sameAsset {
					err = tx.QueryRowContext(ctx, "SELECT payload,duration_ms FROM native_profile_soundtracks WHERE account_id=$1 AND asset_id=$2", subject, *asset).
						Scan(&clean, &duration)
					if err != nil { return err }
				} else {
					var raw []byte
					err = tx.QueryRowContext(ctx, `SELECT payload FROM native_story_uploads
					 WHERE id=$1 AND owner_id=$2 AND story_id IS NULL AND message_id IS NULL
					   AND media_type='audio/wav' AND payload IS NOT NULL AND expires_at>now() FOR UPDATE`, *asset, viewer).Scan(&raw)
					if errors.Is(err, sql.ErrNoRows) {
                        if expiry:=profileAudioExpiry(ctx,tx,viewer,*asset);expiry!=nil{return expiry}
                        return fail(404, "Staged audio unavailable.")
                    }
					if err != nil { return err }
					normalized, ms, e := normalizeVoiceBio(raw)
					if e != nil { return fail(400, "Choose a mono, 16-bit PCM WAV at 16 kHz, between 0.5 and 15 seconds.") }
					clean, duration = normalized, &ms
					if _, err = tx.ExecContext(ctx, "UPDATE native_story_uploads SET payload=NULL WHERE id=$1 AND owner_id=$2", *asset, viewer); err != nil { return err }
				}
			}
			state = profileSoundtrackState{asset, duration, b.Visibility, state.Revision + 1}
			if _, err = tx.ExecContext(ctx, `INSERT INTO native_profile_soundtracks(account_id,asset_id,payload,duration_ms,visibility,revision)
			 VALUES($1,$2,$3,$4,$5,$6) ON CONFLICT(account_id) DO UPDATE SET asset_id=excluded.asset_id,
			 payload=excluded.payload,duration_ms=excluded.duration_ms,visibility=excluded.visibility,revision=excluded.revision`,
				subject, state.Asset, clean, state.DurationMS, state.Visibility, state.Revision); err != nil { return err }
			if _, err = tx.ExecContext(ctx, "INSERT INTO account_events(account_id) VALUES($1)", subject); err != nil { return err }
		}
	}
	own := viewer == subject
	if !own && (!tier.Premium || state.Asset == nil || state.Visibility != "connections") {
		return fail(404, "Profile soundtrack unavailable.")
	}
	result:=profileSoundtrackReceipt(viewer,subject,state,tier.Premium)
	if !own {
		if clip, ok := result["clip"].(map[string]any); ok {
			clip["visibilityReceipt"] = s.profileSoundtrackVisibilityReceipt(r,viewer,subject,state)
		}
	}
	if viewer==subject{
		op,e:=readProfileAudioShareOperation(ctx,tx,viewer,"profile-soundtrack",state.Asset,state.Revision,state.Visibility)
		if e!=nil{return e}
		profileAudioSharePayload(result,state.Asset,op)
	}
	if err = tx.Commit(); err != nil { return err }
	respond(w,200,result)
	return nil
}

func profileSoundtrackReceipt(viewer, subject string, state profileSoundtrackState, eligible bool) map[string]any {
	var clip any
	if eligible && state.Asset != nil && state.DurationMS != nil {
		clip = map[string]any{"path": "/api/uploads/profile-soundtrack/" + subject + "/" + *state.Asset, "durationMs": *state.DurationMS}
	}
	result := map[string]any{"soundtrackVersion": 1, "viewerId": viewer, "subjectId": subject, "clip": clip}
	if viewer == subject {
		result["settings"] = map[string]any{"revision": state.Revision, "visibility": state.Visibility,
			"canUpload": eligible, "hasRecording": state.Asset != nil}
	}
	return result
}

// This separate route cannot be misinterpreted as deleting an upload by
// an older gateway. Privacy can always be reduced without touching bytes.
func (s *server) nativeProfileSoundtrackVisibility(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.actor(r)
	if err != nil { return err }
	if r.PathValue("subject") != owner { return fail(403, "Only the owner can change soundtrack sharing.") }
	var b struct {
		UserID string `json:"userId"`
		Visibility string `json:"visibility"`
		Revision *int64 `json:"expectedRevision"`
		Operation string `json:"operationId,omitempty"`
		Asset string `json:"expectedAssetId,omitempty"`
	}
	if err = decode(w, r, &b); err != nil { return err }
	if b.UserID != owner { return fail(403, "Account mismatch.") }
	if !oneOf(b.Visibility, "private", "connections") || b.Revision == nil || *b.Revision < 0 || *b.Revision >= 1<<62 {
		return fail(400, "Choose a visibility and its reviewed revision.")
	}
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil { return err }
	defer tx.Rollback()
	if err = lockAccounts(ctx, tx, owner); err != nil { return err }
	if err = validSession(ctx, tx, r, owner); err != nil { return err }
	state, err := readProfileSoundtrack(ctx, tx, owner)
	if err != nil { return err }
	if state.Asset == nil { return fail(404, "No soundtrack to share.") }
	op,err:=readProfileAudioShareOperation(ctx,tx,owner,"profile-soundtrack",state.Asset,state.Revision,state.Visibility)
	if err!=nil{return err}
	modern:=b.Operation!=""||b.Asset!=""
	if modern&&(!connectionOperationID.MatchString(b.Operation)||!profileAudioStageAsset.MatchString(b.Asset)){
		return fail(400,"Review the exact soundtrack before changing its audience.")
	}
	replay:=modern&&op!=nil&&op.Operation==b.Operation
	if replay&&(op.Reviewed!=*b.Revision||op.Asset!=b.Asset||op.Visibility!=b.Visibility){return fail(409,"This sharing operation changed.")}
	if !replay&&(state.Revision!=*b.Revision||(modern&&*state.Asset!=b.Asset)){
		return fail(409,"The soundtrack changed. Review the current audio before updating its audience.")
	}
	tier, err := membershipAt(ctx, tx, owner)
	if err != nil { return err }
	if !replay && b.Visibility == "connections" && !tier.Premium {
		return fail(403, "Sharing custom audio requires Pro, Elite or Legacy membership.")
	}
	if !replay && state.Visibility != b.Visibility {
        op=nil
		state.Revision++
		state.Visibility = b.Visibility
		if _, err = tx.ExecContext(ctx, "UPDATE native_profile_soundtracks SET visibility=$2,revision=$3 WHERE account_id=$1", owner, state.Visibility, state.Revision); err != nil { return err }
		if _, err = tx.ExecContext(ctx, "INSERT INTO account_events(account_id) VALUES($1)", owner); err != nil { return err }
	}
	if modern&&!replay{
		op=&profileAudioShareOperation{Operation:b.Operation,Asset:b.Asset,Reviewed:*b.Revision,Revision:state.Revision,Visibility:state.Visibility}
		if err=writeProfileAudioShareOperation(ctx,tx,owner,"profile-soundtrack",*op);err!=nil{return err}
	}
	result:=profileSoundtrackReceipt(owner,owner,state,tier.Premium)
	profileAudioSharePayload(result,state.Asset,op)
	if err = tx.Commit(); err != nil { return err }
	w.Header().Set("Cache-Control","private, no-store")
	w.Header().Set("Vary","Authorization")
	respond(w,200,result)
	return nil
}

func (s *server) profileSoundtrackVisibilityReceipt(r *http.Request, viewer, subject string, state profileSoundtrackState) string {
	if viewer==subject || state.Asset==nil { return "" }
	return s.digest("profile-soundtrack-visibility-v1",viewer,hashToken(bearer(r)),subject,
		*state.Asset,strconv.FormatInt(state.Revision,10),state.Visibility)
}

func (s *server) nativeProfileSoundtrackRead(w http.ResponseWriter, r *http.Request) error {
	viewer, err := s.actor(r)
	if err != nil { return err }
	subject, asset, ctx := r.PathValue("subject"), r.PathValue("asset"), r.Context()
	if !nativeCursorID.MatchString(subject) || !profileSoundtrackAssetRE.MatchString(asset) { return fail(404, "Profile soundtrack unavailable.") }
	tx, err := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil { return err }
	defer tx.Rollback()
	if err = validSession(ctx, tx, r, viewer); err != nil { return err }
	if err = expressionAudience(ctx, tx, viewer, subject); err != nil { return err }
	tier, err := membershipAt(ctx, tx, subject)
	if err != nil { return err }
	if !tier.Premium { return fail(404, "Profile soundtrack unavailable.") }
	state, err := readProfileSoundtrack(ctx, tx, subject)
	if err != nil { return err }
	if state.Asset == nil || *state.Asset != asset || (viewer != subject && state.Visibility != "connections") {
		return fail(404, "Profile soundtrack unavailable.")
	}
	tag := s.profileSoundtrackVisibilityReceipt(r,viewer,subject,state)
	requested := r.Header.Values("X-Anuxeve-Audio-Review")
	if len(requested)>1 || (len(requested)==1 &&
		(tag=="" || !hmac.Equal([]byte(requested[0]),[]byte(tag)))) {
		return fail(404,"Profile soundtrack unavailable.")
	}
	deadline,err:=nativePaidBenefitUntil(ctx,tx,subject,false)
	if err!=nil{return err}
	if !deadline.After(time.Now()){return fail(404,"Profile soundtrack unavailable.")}
	var wav []byte
	if err = tx.QueryRowContext(ctx, "SELECT payload FROM native_profile_soundtracks WHERE account_id=$1 AND asset_id=$2", subject, asset).Scan(&wav); err != nil { return err }
	if err = tx.Commit(); err != nil { return err }
	remaining:=min(int64(6000),time.Until(deadline).Milliseconds())
	if remaining<=0{return fail(404,"Profile soundtrack unavailable.")}
	respondProfileAudioLease(w,r,viewer,subject,asset,"profile-soundtrack",wav,remaining,tag)
	return nil
}
