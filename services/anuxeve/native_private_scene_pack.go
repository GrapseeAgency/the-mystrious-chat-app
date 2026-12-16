package main

import (
	"bytes"
	"context"
	"database/sql"
	"encoding/hex"
	"encoding/json"
	"errors"
	"io"
	"mime"
	"net/http"
)

const (
	maxPrivateScenePackRevision = int64(1<<53 - 1)
	privateScenePackVersion     = 1
)

type privateScenePackInput struct {
	operation string
	expected  int64
	content   *profileScenePackV1 // nil means an explicit deletion
}

type privateScenePackState struct {
	revision, reviewed int64
	operation, kind    string
	recipe, digest     []byte
}

type privateScenePackOperationReceipt struct {
	OperationID      string `json:"operationId"`
	Kind             string `json:"kind"`
	ReviewedRevision int64  `json:"reviewedRevision"`
	Revision         int64  `json:"revision"`
}

type privateScenePackContentReceipt struct {
	Recipe string `json:"recipe"`
	SHA256 string `json:"sha256"`
}

type privateScenePackReceipt struct {
	Version   int                               `json:"version"`
	OwnerID   string                            `json:"ownerId"`
	Revision  int64                             `json:"revision"`
	Available bool                              `json:"available"`
	HasPack   bool                              `json:"hasPack"`
	CanSave   bool                              `json:"canSave"`
	CanDelete bool                              `json:"canDelete"`
	Pack      *privateScenePackContentReceipt   `json:"pack,omitempty"`
	Operation *privateScenePackOperationReceipt `json:"operation,omitempty"`
}

func readPrivateScenePackInput(w http.ResponseWriter, r *http.Request) (privateScenePackInput, error) {
	var invalid privateScenePackInput
	bad := func() error { return fail(400, "Review the private pack and its current revision.") }
	mediaType, _, err := mime.ParseMediaType(r.Header.Get("Content-Type"))
	if err != nil || mediaType != "application/json" {
		return invalid, fail(415, "Use a JSON scene-pack request.")
	}
	raw, err := io.ReadAll(http.MaxBytesReader(w, r.Body, 4096))
	if err != nil {
		var limit *http.MaxBytesError
		if errors.As(err, &limit) {
			return invalid, fail(413, "The scene-pack request is too large.")
		}
		return invalid, bad()
	}
	d := json.NewDecoder(bytes.NewReader(raw))
	token, err := d.Token()
	if err != nil || token != json.Delim('{') {
		return invalid, bad()
	}
	var request privateScenePackInput
	var expected *int64
	var recipe json.RawMessage
	seen := make(map[string]bool, 3)
	for d.More() {
		token, err := d.Token()
		name, ok := token.(string)
		if err != nil || !ok || seen[name] {
			return invalid, bad()
		}
		seen[name] = true
		switch name {
		case "operationId":
			err = d.Decode(&request.operation)
		case "expectedRevision":
			err = d.Decode(&expected)
		case "recipe":
			err = d.Decode(&recipe)
		default:
			return invalid, bad()
		}
		if err != nil {
			return invalid, bad()
		}
	}
	token, err = d.Token()
	if err != nil || token != json.Delim('}') || d.Decode(new(any)) != io.EOF ||
		!connectionOperationID.MatchString(request.operation) || expected == nil ||
		*expected < 0 || *expected >= maxPrivateScenePackRevision || len(recipe) == 0 {
		return invalid, bad()
	}
	request.expected = *expected
	if bytes.Equal(recipe, []byte("null")) {
		return request, nil
	}
	var text string
	if err = json.Unmarshal(recipe, &text); err != nil {
		return invalid, bad()
	}
	content, err := parseProfileScenePackV1([]byte(text))
	if err != nil {
		return invalid, fail(400, "Choose a valid Scene Pack v1 recipe.")
	}
	request.content = &content
	return request, nil
}

func privateScenePackTable(ctx context.Context, tx *sql.Tx) (bool, error) {
	var present bool
	err := tx.QueryRowContext(ctx, "SELECT to_regclass('native_private_scene_packs') IS NOT NULL").Scan(&present)
	return present, err
}

func privateScenePackExists(ctx context.Context, tx *sql.Tx, owner string) (bool, bool, error) {
	installed, err := privateScenePackTable(ctx, tx)
	if err != nil || !installed {
		return installed, false, err
	}
	var present bool
	err = tx.QueryRowContext(ctx, "SELECT EXISTS(SELECT 1 FROM native_private_scene_packs WHERE account_id=$1)", owner).Scan(&present)
	return true, present, err
}

func readPrivateScenePack(ctx context.Context, tx *sql.Tx, owner string) (privateScenePackState, error) {
	var state privateScenePackState
	err := tx.QueryRowContext(ctx, `SELECT revision,reviewed_revision,operation_id,mutation_kind,recipe,digest
 FROM native_private_scene_packs WHERE account_id=$1`, owner).Scan(
		&state.revision, &state.reviewed, &state.operation, &state.kind, &state.recipe, &state.digest)
	if errors.Is(err, sql.ErrNoRows) {
		return privateScenePackState{}, nil
	}
	return state, err
}

func (s *server) nativePrivateScenePack(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	if r.URL.RawQuery != "" {
		return fail(400, "The private pack belongs to the signed-in account.")
	}
	write := r.Method == http.MethodPatch
	var request privateScenePackInput
	if write {
		request, err = readPrivateScenePackInput(w, r)
		if err != nil {
			return err
		}
	}
	ctx := r.Context()
	var options *sql.TxOptions
	if !write {
		options = &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead}
	}
	tx, err := s.db.BeginTx(ctx, options)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if write {
		if err = lockAccounts(ctx, tx, owner); err != nil {
			return err
		}
		var sessionOwner string
		err = tx.QueryRowContext(ctx, `SELECT account_id FROM sessions WHERE token_hash=$1 AND account_id=$2
 AND revoked_at IS NULL AND expires_at>clock_timestamp() FOR SHARE`, hashToken(bearer(r)), owner).Scan(&sessionOwner)
		if errors.Is(err, sql.ErrNoRows) {
			return fail(401, "Sign in again.")
		}
		if err != nil {
			return err
		}
	} else if err = validSession(ctx, tx, r, owner); err != nil {
		return err
	}
	result := privateScenePackReceipt{Version: privateScenePackVersion, OwnerID: owner}
	installed, err := privateScenePackTable(ctx, tx)
	if err != nil {
		return err
	}
	if !installed {
		if write {
			return fail(503, "Private scene storage is unavailable.")
		}
		if err = tx.Commit(); err != nil {
			return err
		}
		respond(w, 200, result)
		return nil
	}
	var erasing bool
	if err = tx.QueryRowContext(ctx, "SELECT anuxeve_account_erasure_in_progress($1)", owner).Scan(&erasing); err != nil {
		return err
	}
	if erasing {
		return fail(404, "Private scene storage is unavailable.")
	}
	result.Available = s.privateScenePackEnabled
	if result.Available {
		m, err := membershipAt(ctx, tx, owner)
		if err != nil {
			return err
		}
		result.CanSave = m.Premium && oneOf(m.Tier, "elite", "legacy")
	}
	state, err := readPrivateScenePack(ctx, tx, owner)
	if err != nil {
		return err
	}
	if write {
		kind := "delete"
		var recipe, digest []byte
		if request.content != nil {
			if !result.Available {
				return fail(503, "Private scene saving is unavailable.")
			}
			if !result.CanSave {
				return fail(403, "Saving a private scene requires Elite or Legacy access.")
			}
			kind, recipe, digest = "save", []byte(request.content.recipe), request.content.digest[:]
		}
		if request.operation == state.operation {
			if kind != state.kind || request.expected != state.reviewed ||
				!bytes.Equal(recipe, state.recipe) || !bytes.Equal(digest, state.digest) {
				return fail(409, "This scene operation already has different details.")
			}
		} else {
			if request.expected != state.revision || state.revision >= maxPrivateScenePackRevision {
				return fail(409, "The private scene changed. Review the latest revision.")
			}
			if kind == "delete" && state.recipe == nil {
				return fail(409, "There is no saved private scene to delete.")
			}
			next := state.revision + 1
			var written int64
			err = tx.QueryRowContext(ctx, `INSERT INTO native_private_scene_packs
 (account_id,revision,reviewed_revision,operation_id,mutation_kind,recipe,digest)
 VALUES($1,$2,$3,$4,$5,$6,$7)
 ON CONFLICT(account_id) DO UPDATE SET revision=excluded.revision,reviewed_revision=excluded.reviewed_revision,
 operation_id=excluded.operation_id,mutation_kind=excluded.mutation_kind,recipe=excluded.recipe,digest=excluded.digest
 WHERE native_private_scene_packs.revision=excluded.reviewed_revision
 RETURNING revision`, owner, next, request.expected, request.operation, kind, recipe, digest).Scan(&written)
			if errors.Is(err, sql.ErrNoRows) {
				return fail(409, "The private scene changed. Review the latest revision.")
			}
			if err != nil {
				return err
			}
			state = privateScenePackState{revision: written, reviewed: request.expected, operation: request.operation,
				kind: kind, recipe: recipe, digest: digest}
		}
	}
	result.Revision = state.revision
	result.HasPack = state.recipe != nil
	result.CanDelete = result.HasPack
	if result.HasPack && result.CanSave {
		checked, err := parseProfileScenePackV1(state.recipe)
		if err != nil || checked.recipe != string(state.recipe) || !bytes.Equal(checked.digest[:], state.digest) {
			return errors.New("inconsistent stored private scene")
		}
		result.Pack = &privateScenePackContentReceipt{Recipe: checked.recipe, SHA256: hex.EncodeToString(state.digest)}
	}
	if state.operation != "" && (result.CanSave || state.kind == "delete") {
		result.Operation = &privateScenePackOperationReceipt{
			OperationID: state.operation, Kind: state.kind, ReviewedRevision: state.reviewed, Revision: state.revision,
		}
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, 200, result)
	return nil
}
