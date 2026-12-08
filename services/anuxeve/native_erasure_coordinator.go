package main

import (
	"context"
	"database/sql"
	"errors"
	"time"
)

const (
	nativeErasureIsolate   = "isolate"
	nativeErasureChat      = "chat"
	nativeErasurePublic    = "public"
	nativeErasureProfile   = "profile"
	nativeErasureWorkspace = "workspace"

	nativeErasureDrained  = "phase_drained"
	nativeErasureProgress = "phase_progress"
	nativeErasureDeferred = "phase_deferred"
	nativeErasureRetry    = "phase_retry"
)

// An internal result. In particular, "retention_review_needed" is not an
// account deletion receipt or evidence that all local data was removed.
type nativeErasureStepResult struct {
	Phase string
	State string
}

type nativeErasureStepScope struct {
	owner, operation string
	phase, nonce     string
}

type nativeErasureCursor struct {
	isolationRecorded, processingStarted                             bool
	chatDrained, publicDrained, profileDrained, workspaceDrained     bool
	chatDeferred, publicDeferred, profileDeferred, workspaceDeferred bool
	publicReviewed, profileReviewed, workspaceReviewed               bool
	lastPhase                                                        string
}

func (c nativeErasureCursor) choose(reconsiderDeferred bool) nativeErasureStepResult {
	if !c.isolationRecorded || !c.processingStarted {
		return nativeErasureStepResult{Phase: nativeErasureIsolate}
	}
	if c.chatDrained && c.publicDrained && c.profileDrained && c.workspaceDrained {
		return nativeErasureStepResult{State: "retention_review_needed"}
	}

	type candidate struct {
		phase                    string
		done, deferred, reviewed bool
	}
	phases := [...]candidate{
		{nativeErasureChat, c.chatDrained, c.chatDeferred, true},
		{nativeErasurePublic, c.publicDrained, c.publicDeferred, c.publicReviewed},
		{nativeErasureProfile, c.profileDrained, c.profileDeferred, c.profileReviewed},
		{nativeErasureWorkspace, c.workspaceDrained, c.workspaceDeferred, c.workspaceReviewed},
	}
	start := 0
	for i, phase := range phases {
		if phase.phase == c.lastPhase {
			start = (i + 1) % len(phases)
		}
	}
	// Rotate bounded phases so a long chat history doesn't starve an
	// independently reviewed profile or publication cleanup.
	for pass := 0; pass < 2; pass++ {
		if pass == 1 && !reconsiderDeferred {
			break
		}
		for i := range phases {
			phase := phases[(start+i)%len(phases)]
			if !phase.done && phase.reviewed && phase.deferred == (pass == 1) {
				return nativeErasureStepResult{Phase: phase.phase}
			}
		}
	}
	for _, phase := range phases {
		if !phase.done && !phase.reviewed {
			return nativeErasureStepResult{State: "phase_review_needed"}
		}
	}
	return nativeErasureStepResult{State: "blocked_content_remaining"}
}

// Selects one step per explicit internal call. No route, command, or
// background worker calls this function. A future authorized caller
// should reconsider a deferred phase only after its blocker changes.
func (s *server) runNativeErasureStep(ctx context.Context, owner, operation string, reconsiderDeferred bool) (nativeErasureStepResult, error) {
	claimCtx, cancelClaim := context.WithTimeout(ctx, 4*time.Second)
	scope, result, err := s.claimNativeErasureStep(claimCtx, owner, operation, reconsiderDeferred)
	cancelClaim()
	if err != nil || scope.nonce == "" {
		return result, err
	}

	workCtx, cancelWork := context.WithTimeout(ctx, 20*time.Second)
	state, workErr := s.performNativeErasurePhase(workCtx, scope)
	cancelWork()
	if workErr != nil {
		state = nativeErasureRetry
	}
	// Recover the lease even if the caller canceled after the commit. If
	// the commit was uncertain, leave this phase retryable; each primitive
	// reevaluates its owner-bound state from the database.
	finishCtx, cancelFinish := context.WithTimeout(context.WithoutCancel(ctx), 4*time.Second)
	defer cancelFinish()
	if err := s.finishNativeErasureStep(finishCtx, scope, state); err != nil {
		return nativeErasureStepResult{Phase: scope.phase, State: "checkpoint_unconfirmed"}, errors.Join(workErr, err)
	}
	return nativeErasureStepResult{Phase: scope.phase, State: state}, workErr
}

func (s *server) claimNativeErasureStep(ctx context.Context, owner, operation string, reconsiderDeferred bool) (nativeErasureStepScope, nativeErasureStepResult, error) {
	var scope nativeErasureStepScope
	var result nativeErasureStepResult
	if !nativeCursorID.MatchString(owner) || !clientIDRE.MatchString(operation) {
		return scope, result, errors.New("invalid erasure coordination scope")
	}
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return scope, result, err
	}
	defer tx.Rollback()

	var cursor nativeErasureCursor
	err = tx.QueryRowContext(ctx, `SELECT r.processing_started_at IS NOT NULL,
 coalesce(r.publication_cleanup_reviewed_at<=clock_timestamp(),false),
 coalesce(r.profile_cleanup_reviewed_at<=clock_timestamp(),false),
 coalesce(r.workspace_cleanup_reviewed_at<=clock_timestamp(),false)
 FROM native_account_deletion_requests r WHERE r.owner_id=$1 AND r.operation_id=$2
 AND r.processing_reviewed_at<=clock_timestamp() FOR UPDATE`, owner, operation).
		Scan(&cursor.processingStarted, &cursor.publicReviewed, &cursor.profileReviewed, &cursor.workspaceReviewed)
	if errors.Is(err, sql.ErrNoRows) {
		return scope, nativeErasureStepResult{State: "processing_review_needed"}, nil
	}
	if err != nil {
		return scope, result, err
	}
	if _, err = tx.ExecContext(ctx, `INSERT INTO native_account_erasure_progress(owner_id,operation_id)
 VALUES($1,$2) ON CONFLICT(owner_id) DO NOTHING`, owner, operation); err != nil {
		return scope, result, err
	}
	var leased bool
	err = tx.QueryRowContext(ctx, `SELECT isolated_at IS NOT NULL, chat_drained_at IS NOT NULL,
 public_drained_at IS NOT NULL, profile_drained_at IS NOT NULL, workspace_drained_at IS NOT NULL,
 chat_deferred, public_deferred, profile_deferred, workspace_deferred,
 coalesce(last_phase,''), coalesce(claim_expires_at>clock_timestamp(),false)
 FROM native_account_erasure_progress WHERE owner_id=$1 AND operation_id=$2 FOR UPDATE`, owner, operation).
		Scan(&cursor.isolationRecorded, &cursor.chatDrained, &cursor.publicDrained, &cursor.profileDrained, &cursor.workspaceDrained,
			&cursor.chatDeferred, &cursor.publicDeferred, &cursor.profileDeferred, &cursor.workspaceDeferred, &cursor.lastPhase, &leased)
	if err != nil {
		return scope, result, err
	}
	if leased {
		return scope, nativeErasureStepResult{State: "phase_busy"}, nil
	}
	result = cursor.choose(reconsiderDeferred)
	if result.Phase == "" {
		return scope, result, nil
	}
	nonce, err := randomHex(16)
	if err != nil {
		return scope, result, err
	}
	if _, err = tx.ExecContext(ctx, `UPDATE native_account_erasure_progress SET
 claim_nonce=$3,claim_phase=$4,claim_expires_at=clock_timestamp()+interval '60 seconds'
 WHERE owner_id=$1 AND operation_id=$2`, owner, operation, nonce, result.Phase); err != nil {
		return scope, result, err
	}
	if err = tx.Commit(); err != nil {
		return scope, result, err
	}
	return nativeErasureStepScope{owner: owner, operation: operation, nonce: nonce, phase: result.Phase}, result, nil
}

func (s *server) performNativeErasurePhase(ctx context.Context, scope nativeErasureStepScope) (string, error) {
	switch scope.phase {
	case nativeErasureIsolate:
		_, err := s.beginNativeErasureIsolation(ctx, scope.owner, scope.operation)
		return nativeErasureDrained, err
	case nativeErasureChat:
		out, err := s.eraseNativeAccountContentBatch(ctx, scope.owner, scope.operation)
		return nativeErasurePhaseOutcome(out.MessagesRemain || out.ArchiveRemains || out.UpdatesRemain,
			out.MessagesRedacted > 0 || out.AvatarRemoved || out.ArchiveRemoved > 0 || out.UpdatesRedacted > 0), err
	case nativeErasurePublic:
		out, err := s.eraseNativePublicContentBatch(ctx, scope.owner, scope.operation)
		return nativeErasurePhaseOutcome(out.PublicPostsRemain || out.StoriesRemain,
			out.PublicPostsScrubbed+out.PublicPostsHidden+out.StoriesScrubbed+out.DraftUploadsCleared > 0), err
	case nativeErasureProfile:
		out, err := s.eraseNativeProfileBatch(ctx, scope.owner, scope.operation)
		return nativeErasurePhaseOutcome(out.ProfileMediaRemain,
			out.DiscoveryWithdrawn || out.ProfileChanged || out.ImagesCleared > 0), err
	case nativeErasureWorkspace:
		out, err := s.eraseNativeWorkspaceBatch(ctx, scope.owner, scope.operation)
		return nativeErasurePhaseOutcome(out.Remaining, out.RowsCleared > 0), err
	default:
		return nativeErasureRetry, errors.New("unknown erasure phase")
	}
}

func nativeErasurePhaseOutcome(remains, changed bool) string {
	if !remains {
		return nativeErasureDrained
	}
	if changed {
		return nativeErasureProgress
	}
	return nativeErasureDeferred
}

func (s *server) finishNativeErasureStep(ctx context.Context, scope nativeErasureStepScope, state string) error {
	res, err := s.db.ExecContext(ctx, `UPDATE native_account_erasure_progress SET
 isolated_at=CASE WHEN $4='isolate' AND $5='phase_drained' THEN coalesce(isolated_at,clock_timestamp()) ELSE isolated_at END,
 chat_drained_at=CASE WHEN $4='chat' AND $5='phase_drained' THEN coalesce(chat_drained_at,clock_timestamp()) ELSE chat_drained_at END,
 public_drained_at=CASE WHEN $4='public' AND $5='phase_drained' THEN coalesce(public_drained_at,clock_timestamp()) ELSE public_drained_at END,
 profile_drained_at=CASE WHEN $4='profile' AND $5='phase_drained' THEN coalesce(profile_drained_at,clock_timestamp()) ELSE profile_drained_at END,
 workspace_drained_at=CASE WHEN $4='workspace' AND $5='phase_drained' THEN coalesce(workspace_drained_at,clock_timestamp()) ELSE workspace_drained_at END,
 chat_deferred=CASE WHEN $4='chat' AND $5<>'phase_retry' THEN $5='phase_deferred' ELSE chat_deferred END,
 public_deferred=CASE WHEN $4='public' AND $5<>'phase_retry' THEN $5='phase_deferred' ELSE public_deferred END,
 profile_deferred=CASE WHEN $4='profile' AND $5<>'phase_retry' THEN $5='phase_deferred' ELSE profile_deferred END,
 workspace_deferred=CASE WHEN $4='workspace' AND $5<>'phase_retry' THEN $5='phase_deferred' ELSE workspace_deferred END,
 last_phase=$4,last_state=$5,last_attempt_at=clock_timestamp(),
 claim_nonce=NULL,claim_phase=NULL,claim_expires_at=NULL
 WHERE owner_id=$1 AND operation_id=$2 AND claim_nonce=$3 AND claim_phase=$4
 AND claim_expires_at>clock_timestamp()`, scope.owner, scope.operation, scope.nonce, scope.phase, state)
	if err != nil {
		return err
	}
	n, err := res.RowsAffected()
	if err != nil {
		return err
	}
	if n != 1 {
		return errors.New("erasure checkpoint lease unavailable")
	}
	return nil
}
