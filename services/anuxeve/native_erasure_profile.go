package main

import (
	"context"
	"database/sql"
	"errors"
)

const nativeProfileErasureMediaLimit = 64

type nativeProfileErasureBatch struct {
	DiscoveryWithdrawn bool
	ModerationHold      bool
	ProfileChanged      bool
	ImagesCleared       int64
	ProfileMediaRemain  bool
}

// This dormant phase is callable only by a future authorized coordinator.
// It touches owner-scoped profile assets and public visibility, not shared
// group photos, another account's content, or membership and report data.
func (s *server) eraseNativeProfileBatch(ctx context.Context, owner, operation string) (nativeProfileErasureBatch, error) {
	var out nativeProfileErasureBatch
	if !nativeCursorID.MatchString(owner) || !clientIDRE.MatchString(operation) {
		return out, errors.New("invalid profile erasure scope")
	}
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return out, err
	}
	defer tx.Rollback()
	if err = lockAccounts(ctx, tx, owner); err != nil {
		return out, err
	}
	var receipt string
	err = tx.QueryRowContext(ctx, `SELECT operation_id FROM native_account_deletion_requests
 WHERE owner_id=$1 AND operation_id=$2 AND processing_started_at<=clock_timestamp()
 AND processing_reviewed_at<=processing_started_at AND profile_cleanup_reviewed_at<=clock_timestamp()
 FOR UPDATE`, owner, operation).Scan(&receipt)
	if errors.Is(err, sql.ErrNoRows) {
		return out, errors.New("profile erasure not authorized")
	}
	if err != nil {
		return out, err
	}
	var quiet bool
	err = tx.QueryRowContext(ctx, `SELECT NOT EXISTS(SELECT 1 FROM sessions WHERE account_id=$1
 AND revoked_at IS NULL AND expires_at>clock_timestamp()) AND NOT EXISTS(SELECT 1 FROM native_scheduled_messages
 WHERE owner_id=$1 AND sent_at IS NULL AND cancelled_at IS NULL)`, owner).Scan(&quiet)
	if err != nil {
		return out, err
	}
	if !quiet {
		return out, errors.New("profile erasure requires an isolated account")
	}
	out.ModerationHold, err = nativeProfileUnderModerationReview(ctx, tx, owner)
	if err != nil {
		return nativeProfileErasureBatch{}, err
	}
	out.DiscoveryWithdrawn, err = withdrawNativeErasedProfileDiscovery(ctx, tx, owner)
	if err != nil {
		return nativeProfileErasureBatch{}, err
	}

	// Account reports do not bind particular profile images or audio. Keep
	// potentially relevant bytes in this path until their disposition is
	// reviewed separately. Do not delete reports or provider evidence.
	if !out.ModerationHold {
		if err := scrubNativeErasedProfile(ctx, tx, owner, &out); err != nil {
			return nativeProfileErasureBatch{}, err
		}
	}
	// Private packs are never exposed to others and have no report-linked
	// version. Remove the complete owner-only slot, including its latest
	// receipt, in this reviewed isolated scope regardless of serving flag.
	packInstalled, err := privateScenePackTable(ctx, tx)
	if err != nil {
		return nativeProfileErasureBatch{}, err
	}
	if packInstalled {
		result, err := tx.ExecContext(ctx, "DELETE FROM native_private_scene_packs WHERE account_id=$1", owner)
		if err != nil {
			return nativeProfileErasureBatch{}, err
		}
		rows, err := result.RowsAffected()
		if err != nil {
			return nativeProfileErasureBatch{}, err
		}
		out.ProfileChanged = out.ProfileChanged || rows > 0
	}
	err = tx.QueryRowContext(ctx, `SELECT
 EXISTS(SELECT 1 FROM accounts WHERE id=$1 AND (avatar_path IS NOT NULL OR cover_path IS NOT NULL OR about<>''))
 OR EXISTS(SELECT 1 FROM profile_media WHERE owner_id=$1)
 OR EXISTS(SELECT 1 FROM native_profile_operations WHERE account_id=$1)
 OR EXISTS(SELECT 1 FROM native_voice_bios WHERE account_id=$1 AND payload IS NOT NULL)
 OR EXISTS(SELECT 1 FROM native_profile_soundtracks WHERE account_id=$1 AND payload IS NOT NULL)
 OR EXISTS(SELECT 1 FROM native_profile_track_links WHERE account_id=$1 AND content_id<>'')
 OR EXISTS(SELECT 1 FROM profile_expression WHERE account_id=$1 AND (music<>'none' OR visibility<>'private'))
 OR EXISTS(SELECT 1 FROM native_settings_operations WHERE account_id=$1 AND client_id IN ($2,$3))`,
		owner, profileAudioShareKey("voice-bio"), profileAudioShareKey("profile-soundtrack")).Scan(&out.ProfileMediaRemain)
	if err != nil {
		return nativeProfileErasureBatch{}, err
	}
	if packInstalled {
		var packRemains bool
		if err = tx.QueryRowContext(ctx, "SELECT EXISTS(SELECT 1 FROM native_private_scene_packs WHERE account_id=$1)", owner).Scan(&packRemains); err != nil {
			return nativeProfileErasureBatch{}, err
		}
		out.ProfileMediaRemain = out.ProfileMediaRemain || packRemains
	}
	if out.DiscoveryWithdrawn || out.ProfileChanged || out.ImagesCleared > 0 {
		if _, err = tx.ExecContext(ctx, "INSERT INTO account_events(account_id) VALUES($1)", owner); err != nil {
			return nativeProfileErasureBatch{}, err
		}
	}
	if err = tx.Commit(); err != nil {
		return nativeProfileErasureBatch{}, err
	}
	return out, nil
}

func nativeProfileUnderModerationReview(ctx context.Context, tx *sql.Tx, owner string) (bool, error) {
	var hold bool
	// Report writers also take the target account lock. The callers keep
	// that lock until their cleanup transaction commits.
	err := tx.QueryRowContext(ctx, "SELECT (EXISTS(SELECT 1 FROM native_account_reports WHERE reported_id=$1) OR EXISTS(SELECT 1 FROM native_mask_reports WHERE reported_id=$1))", owner).Scan(&hold)
	return hold, err
}

func withdrawNativeErasedProfileDiscovery(ctx context.Context, tx *sql.Tx, owner string) (bool, error) {
	changed := false
	for _, query := range []string{
		`UPDATE accounts SET discovery='off',region=NULL,worldwide_region=NULL,private_account=true,
 presence='invisible',last_active_at=NULL,revision=revision+1,discovery_revision=discovery_revision+1
 WHERE id=$1 AND (discovery<>'off' OR region IS NOT NULL OR worldwide_region IS NOT NULL
 OR NOT private_account OR presence<>'invisible' OR last_active_at IS NOT NULL)`,
		`UPDATE native_discovery_boosts SET active_until=NULL,revision=revision+1,client_id=NULL,desired=NULL
 WHERE account_id=$1 AND (active_until IS NOT NULL OR client_id IS NOT NULL)`,
		`UPDATE native_activity_sharing SET sharing=false,revision=revision+1,operation=''
 WHERE account_id=$1 AND (sharing OR operation<>'')`,
		"DELETE FROM native_activity_leases WHERE account_id=$1",
		"DELETE FROM native_activity_manual WHERE account_id=$1",
	} {
		res, err := tx.ExecContext(ctx, query, owner)
		if err != nil {
			return false, err
		}
		n, err := res.RowsAffected()
		if err != nil {
			return false, err
		}
		changed = changed || n > 0
	}
	return changed, nil
}

func scrubNativeErasedProfile(ctx context.Context, tx *sql.Tx, owner string, out *nativeProfileErasureBatch) error {
	for _, query := range []string{
		`UPDATE accounts SET avatar_path=NULL,cover_path=NULL,about='',revision=revision+1
 WHERE id=$1 AND (avatar_path IS NOT NULL OR cover_path IS NOT NULL OR about<>'')`,
		`UPDATE native_voice_bios SET asset_id=NULL,payload=NULL,duration_ms=NULL,visibility='private',revision=revision+1
 WHERE account_id=$1 AND (payload IS NOT NULL OR visibility<>'private')`,
		`UPDATE native_profile_soundtracks SET asset_id=NULL,payload=NULL,duration_ms=NULL,visibility='private',revision=revision+1
 WHERE account_id=$1 AND (payload IS NOT NULL OR visibility<>'private')`,
		`UPDATE native_profile_track_links SET provider='',content_id='',visibility='private',revision=revision+1
 WHERE account_id=$1 AND (content_id<>'' OR visibility<>'private')`,
		`UPDATE profile_expression SET music='none',visibility='private',revision=revision+1
 WHERE account_id=$1 AND (music<>'none' OR visibility<>'private')`,
	} {
		res, err := tx.ExecContext(ctx, query, owner)
		if err != nil {
			return err
		}
		n, err := res.RowsAffected()
		if err != nil {
			return err
		}
		out.ProfileChanged = out.ProfileChanged || n > 0
	}

	res, err := tx.ExecContext(ctx, `WITH selected AS (
 SELECT client_id FROM native_profile_operations WHERE account_id=$1 ORDER BY client_id LIMIT $2 FOR UPDATE
 ) DELETE FROM native_profile_operations p USING selected
 WHERE p.account_id=$1 AND p.client_id=selected.client_id`, owner, nativeProfileErasureMediaLimit)
	if err != nil {
		return err
	}
	n, err := res.RowsAffected()
	if err != nil {
		return err
	}
	out.ProfileChanged = out.ProfileChanged || n > 0

	res, err = tx.ExecContext(ctx, `DELETE FROM native_settings_operations
 WHERE account_id=$1 AND client_id IN ($2,$3)`, owner,
		profileAudioShareKey("voice-bio"), profileAudioShareKey("profile-soundtrack"))
	if err != nil {
		return err
	}
	n, err = res.RowsAffected()
	if err != nil {
		return err
	}
	out.ProfileChanged = out.ProfileChanged || n > 0

	res, err = tx.ExecContext(ctx, `WITH selected AS (
 SELECT id FROM profile_media WHERE owner_id=$1 ORDER BY id LIMIT $2 FOR UPDATE
 ) DELETE FROM profile_media p USING selected WHERE p.id=selected.id AND p.owner_id=$1`,
		owner, nativeProfileErasureMediaLimit)
	if err != nil {
		return err
	}
	out.ImagesCleared, err = res.RowsAffected()
	return err
}
