package main

import (
	"bytes"
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"io"
	"os"
	"time"
)

type nativeErasureInventoryInput struct {
	Owner     string `json:"ownerId"`
	Operation string `json:"operationId"`
}

type nativeErasureInventory struct {
	Version             int      `json:"version"`
	Scope               string   `json:"scope"`
	State               string   `json:"state"`
	Observed            []string `json:"observedCategories"`
	Remaining           []string `json:"presentInSnapshot"`
	RetainedThreadRoots bool     `json:"retainedThreadMarkersPresent"`
	NotAssessed         []string `json:"notAssessed"`
	Problem             string   `json:"problem,omitempty"`
}

func emptyNativeErasureInventory() nativeErasureInventory {
	return nativeErasureInventory{
		Version: 1, Scope: "reviewed-local-database-snapshot", State: "unavailable",
		Observed: []string{}, Remaining: []string{},
		NotAssessed: []string{
			"retention or legal approval and removal of the account identity row",
			"unlisted tables, other databases, backups, and storage replicas",
			"external service data and copies already received by others",
			"later writes or changes after the snapshot",
		},
	}
}

func readNativeErasureInventoryInput(input io.Reader) (nativeErasureInventoryInput, error) {
	var scope nativeErasureInventoryInput
	raw, err := io.ReadAll(io.LimitReader(input, 513))
	if err != nil || len(raw) > 512 {
		return scope, errors.New("invalid input")
	}
	decoder := json.NewDecoder(bytes.NewReader(raw))
	if delimiter, err := decoder.Token(); err != nil || delimiter != json.Delim('{') {
		return scope, errors.New("invalid input")
	}
	seen := map[string]bool{}
	for decoder.More() {
		field, err := decoder.Token()
		name, ok := field.(string)
		if err != nil || !ok || seen[name] {
			return nativeErasureInventoryInput{}, errors.New("invalid input")
		}
		seen[name] = true
		switch name {
		case "ownerId":
			err = decoder.Decode(&scope.Owner)
		case "operationId":
			err = decoder.Decode(&scope.Operation)
		default:
			return nativeErasureInventoryInput{}, errors.New("invalid input")
		}
		if err != nil {
			return nativeErasureInventoryInput{}, errors.New("invalid input")
		}
	}
	end, err := decoder.Token()
	if err != nil || end != json.Delim('}') || decoder.Decode(new(any)) != io.EOF ||
		!nativeCursorID.MatchString(scope.Owner) || !clientIDRE.MatchString(scope.Operation) {
		return nativeErasureInventoryInput{}, errors.New("invalid input")
	}
	return scope, nil
}

var nativeErasureInventoryCategories = [...]string{
	"active_sessions",
	"push_device_registrations",
	"pending_sends_or_retained_unsent_bodies",
	"password_reset_challenges",
	"profile_images_about_or_write_receipts",
	"discovery_or_activity_visibility",
	"profile_voices_soundtracks_or_external_links",
	"authored_chat_rows_not_scrubbed",
	"authored_chat_markers_inconsistent",
	"authored_chat_media_or_upload_bytes",
	"authored_message_objects_or_outbox_copies",
	"authored_global_messages",
	"authored_stories_or_owned_unclaimed_uploads",
	"private_workspace_rows_or_receipts",
	"collaborative_room_content",
	"account_support_or_moderation_records",
	"billing_or_membership_evidence",
	"archived_group_text_or_audience",
}

// The query only returns presence bits. It never returns content, IDs,
// counts, subscription evidence, hashes, or private attachments. Any schema
// gap or failure invalidates the entire observation, not just one bit.
const nativeErasureInventorySQL = `SELECT
 EXISTS(SELECT 1 FROM sessions WHERE account_id=$1 AND revoked_at IS NULL AND expires_at>transaction_timestamp()),
 EXISTS(SELECT 1 FROM native_push_devices WHERE account_id=$1),
 EXISTS(SELECT 1 FROM native_scheduled_messages WHERE owner_id=$1 AND sent_at IS NULL AND (cancelled_at IS NULL OR body<>'')),
 EXISTS(SELECT 1 FROM auth_challenges c JOIN accounts a ON a.email=c.email WHERE a.id=$1 AND c.purpose='reset'),
 (
  EXISTS(SELECT 1 FROM accounts WHERE id=$1 AND (avatar_path IS NOT NULL OR cover_path IS NOT NULL OR about<>''))
  OR EXISTS(SELECT 1 FROM profile_media WHERE owner_id=$1)
  OR EXISTS(SELECT 1 FROM native_profile_operations WHERE account_id=$1)
 ),
 (
  EXISTS(SELECT 1 FROM accounts WHERE id=$1 AND (discovery<>'off' OR NOT private_account OR presence<>'invisible'
   OR region IS NOT NULL OR worldwide_region IS NOT NULL OR last_active_at IS NOT NULL))
  OR EXISTS(SELECT 1 FROM native_discovery_boosts WHERE account_id=$1 AND active_until>transaction_timestamp())
  OR EXISTS(SELECT 1 FROM native_activity_sharing WHERE account_id=$1 AND sharing)
  OR EXISTS(SELECT 1 FROM native_activity_leases WHERE account_id=$1)
  OR EXISTS(SELECT 1 FROM native_activity_manual WHERE account_id=$1)
 ),
 (
  EXISTS(SELECT 1 FROM native_voice_bios WHERE account_id=$1 AND payload IS NOT NULL)
  OR EXISTS(SELECT 1 FROM native_profile_soundtracks WHERE account_id=$1 AND payload IS NOT NULL)
  OR EXISTS(SELECT 1 FROM native_profile_track_links WHERE account_id=$1 AND content_id<>'')
  OR EXISTS(SELECT 1 FROM profile_expression WHERE account_id=$1 AND (music<>'none' OR visibility<>'private'))
  OR EXISTS(SELECT 1 FROM native_settings_operations WHERE account_id=$1
    AND client_id IN ('profile-audio-sharing.v1:voice-bio','profile-audio-sharing.v1:profile-soundtrack'))
 ),
 EXISTS(SELECT 1 FROM messages WHERE sender_id=$1 AND native_account_erased_at IS NULL),
 EXISTS(SELECT 1 FROM messages WHERE sender_id=$1 AND native_account_erased_at IS NOT NULL AND
  (deleted_at IS NULL OR body IS DISTINCT FROM 'Deleted message' OR effect IS DISTINCT FROM 'none'
   OR file_name IS NOT NULL OR media_type IS NOT NULL OR media_size IS NOT NULL OR reply_to_id IS NOT NULL
   OR pinned_at IS NOT NULL OR pinned_by IS NOT NULL OR native_kind IS NOT NULL OR duration_ms IS NOT NULL
   OR native_rich_payload IS NOT NULL OR native_view_once OR native_view_grant_hash IS NOT NULL
   OR native_view_session_hash IS NOT NULL OR request_digest IS NOT NULL OR native_request_digest IS NOT NULL)),
 (
  EXISTS(SELECT 1 FROM messages m JOIN message_media a ON a.message_id=m.id WHERE m.sender_id=$1)
  OR EXISTS(SELECT 1 FROM native_story_uploads u JOIN messages m ON m.id=u.message_id
   WHERE m.sender_id=$1 AND u.payload IS NOT NULL)
 ),
 (
  EXISTS(SELECT 1 FROM messages m JOIN native_push_outbox p ON p.message_id=m.id WHERE m.sender_id=$1)
  OR EXISTS(SELECT 1 FROM messages m JOIN native_message_polls p ON p.message_id=m.id WHERE m.sender_id=$1)
  OR EXISTS(SELECT 1 FROM messages m JOIN native_message_mentions p ON p.message_id=m.id WHERE m.sender_id=$1)
 ),
 EXISTS(SELECT 1 FROM global_messages WHERE author_id=$1 AND
  (native_account_erased_at IS NULL OR hidden_at IS NULL OR body IS DISTINCT FROM 'Deleted message')),
 (
  EXISTS(SELECT 1 FROM stories s WHERE s.author_id=$1 AND
   (s.native_account_erased_at IS NULL OR s.caption<>' ' OR s.expires_at>transaction_timestamp()
    OR s.media_type IS NOT NULL OR s.media_size IS NOT NULL OR EXISTS(SELECT 1 FROM story_media a WHERE a.story_id=s.id)))
  OR EXISTS(SELECT 1 FROM native_story_uploads WHERE owner_id=$1 AND message_id IS NULL AND payload IS NOT NULL)
 ),
 (
  EXISTS(SELECT 1 FROM native_composer_drafts WHERE account_id=$1)
  OR EXISTS(SELECT 1 FROM native_composer_operations WHERE account_id=$1)
  OR EXISTS(SELECT 1 FROM native_saved_state WHERE account_id=$1)
  OR EXISTS(SELECT 1 FROM native_saved_operations WHERE account_id=$1)
  OR EXISTS(SELECT 1 FROM native_reminders WHERE account_id=$1)
  OR EXISTS(SELECT 1 FROM native_reminder_operations WHERE account_id=$1)
  OR EXISTS(SELECT 1 FROM native_personal_tasks WHERE owner_id=$1)
  OR EXISTS(SELECT 1 FROM native_personal_task_create_ops WHERE owner_id=$1)
 ),
 (
  EXISTS(SELECT 1 FROM native_whiteboard_strokes WHERE account_id=$1)
  OR EXISTS(SELECT 1 FROM native_group_photos WHERE owner_id=$1)
  OR EXISTS(SELECT 1 FROM native_room_games WHERE player_x=$1 OR player_o=$1)
 ),
 (
  EXISTS(SELECT 1 FROM support_tickets WHERE owner_id=$1)
  OR EXISTS(SELECT 1 FROM support_messages WHERE author_id=$1)
  OR EXISTS(SELECT 1 FROM native_account_reports WHERE reporter_id=$1 OR reported_id=$1)
  OR EXISTS(SELECT 1 FROM native_mask_reports WHERE reporter_id=$1 OR reported_id=$1)
 ),
 (
  EXISTS(SELECT 1 FROM native_store_memberships WHERE account_id=$1)
  OR EXISTS(SELECT 1 FROM native_store_review_memberships WHERE account_id=$1)
  OR EXISTS(SELECT 1 FROM membership_grants WHERE account_id=$1)
 ),
 (EXISTS(SELECT 1 FROM native_group_archive_text WHERE sender_id=$1)
  OR EXISTS(SELECT 1 FROM native_group_archive_audience WHERE account_id=$1)),
 EXISTS(SELECT 1 FROM messages WHERE sender_id=$1 AND native_retained_thread_operation IS NOT NULL)`

func inspectNativeErasureInventory(ctx context.Context, db *sql.DB, scope nativeErasureInventoryInput) nativeErasureInventory {
	out := emptyNativeErasureInventory()
	tx, err := db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		out.Problem = "snapshot_unavailable"
		return out
	}
	defer tx.Rollback()
	var started bool
	err = tx.QueryRowContext(ctx, `SELECT r.processing_started_at IS NOT NULL
 FROM native_account_deletion_requests r
 WHERE r.owner_id=$1 AND r.operation_id=$2 AND r.processing_reviewed_at<=transaction_timestamp()`, scope.Owner, scope.Operation).Scan(&started)
	if errors.Is(err, sql.ErrNoRows) {
		out.Problem = "reviewed_scope_unavailable"
		return out
	}
	if err != nil {
		out.Problem = "snapshot_unavailable"
		return out
	}

	var present [len(nativeErasureInventoryCategories)]bool
	var markers bool
	fields := make([]any, 0, len(present)+1)
	for i := range present {
		fields = append(fields, &present[i])
	}
	fields = append(fields, &markers)
	if err = tx.QueryRowContext(ctx, nativeErasureInventorySQL, scope.Owner).Scan(fields...); err != nil {
		out.Problem = "snapshot_unavailable"
		return out
	}
	packSchema, packPresent, err := privateScenePackExists(ctx, tx, scope.Owner)
	if err != nil {
		out.Problem = "snapshot_unavailable"
		return out
	}
	nearbySchema, nearbyPresent, err := nativeNearbyPresent(ctx, tx, scope.Owner)
	if err != nil {
		out.Problem = "snapshot_unavailable"
		return out
	}
	if err = tx.Commit(); err != nil {
		out.Problem = "snapshot_unavailable"
		return out
	}
	out.State = "reviewed_not_started"
	if started {
		out.State = "processing"
	}
	out.Observed = append(out.Observed, nativeErasureInventoryCategories[:]...)
	for i, yes := range present {
		if yes {
			out.Remaining = append(out.Remaining, nativeErasureInventoryCategories[i])
		}
	}
	// Scope is independent of the serving flag. Old databases with no
	// private pack table do not break the existing inventory query.
	if packSchema {
		const category = "private_scene_pack_or_write_receipt"
		out.Observed = append(out.Observed, category)
		if packPresent {
			out.Remaining = append(out.Remaining, category)
		}
	}
	if nearbySchema {
		const category = "approximate_nearby_lease_or_fence"
		out.Observed = append(out.Observed, category)
		if nearbyPresent {
			out.Remaining = append(out.Remaining, category)
		}
	}
	out.RetainedThreadRoots = markers
	return out
}

// A stand-alone operator diagnostic. Read-only transaction, exact reviewed
// scope over stdin, dedicated connection, no error details that could echo
// database credentials or identifiers. Not a completion receipt.
func writeNativeErasureInventory(input io.Reader, output io.Writer) bool {
	out := emptyNativeErasureInventory()
	scope, err := readNativeErasureInventoryInput(input)
	if err != nil {
		out.Problem = "invalid_scope"
	} else if dsn := os.Getenv("ANUXEVE_ERASURE_AUDIT_DATABASE_URL"); dsn == "" {
		out.Problem = "audit_database_not_configured"
	} else if db, err := sql.Open("pgx", dsn); err != nil {
		out.Problem = "audit_database_not_configured"
	} else {
		defer db.Close()
		db.SetMaxOpenConns(1)
		ctx, cancel := context.WithTimeout(context.Background(), 8*time.Second)
		defer cancel()
		out = inspectNativeErasureInventory(ctx, db, scope)
	}
	if err := json.NewEncoder(output).Encode(out); err != nil {
		return false
	}
	return out.Problem == ""
}
