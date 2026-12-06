package main

import (
	"context"
	"database/sql"
	"errors"
	"log"
	"time"
)

type nativeGroupRingPushJob struct {
	call, device string
	attempt      int
}

func (s *server) queueNativeGroupRingPush(ctx context.Context, tx *sql.Tx, call string) error {
	if s.push == nil {
		return nil
	}
	_, err := tx.ExecContext(ctx, `INSERT INTO native_group_ring_push_outbox(call_id,device_id,device_revision,expires_at)
 SELECT c.id,d.id,d.revision,c.ring_until FROM native_group_calls c
 JOIN rooms r ON r.id=c.room_id JOIN native_group_members gm ON gm.room_id=r.id AND gm.left_at IS NULL
 JOIN accounts a ON a.id=gm.account_id JOIN native_push_devices d ON d.account_id=a.id
 JOIN sessions se ON se.token_hash=d.session_hash AND se.account_id=a.id
 WHERE c.id=$1 AND c.ring_until>now() AND c.ring_by<>a.id AND a.presence<>'dnd'
 AND se.revoked_at IS NULL AND se.expires_at>now()
 AND (($2 AND d.platform='android') OR ($3 AND d.platform='ios' AND d.apns_environment IS NOT NULL))
 AND `+nativeRoomVisible("a.id")+`
 AND NOT EXISTS(SELECT 1 FROM native_room_mutes m WHERE m.room_id=r.id AND m.account_id=a.id AND m.muted_until>now())
 ON CONFLICT DO NOTHING`, call, s.push.firebase != nil, s.push.apple != nil)
	return err
}

func nativeRingQueue(direct bool) string {
	if direct {
		return "native_direct_ring_push_outbox"
	}
	return "native_group_ring_push_outbox"
}

func (s *server) claimNativeRingPush(ctx context.Context, direct bool) (nativeGroupRingPushJob, error) {
	var job nativeGroupRingPushJob
	err := s.db.QueryRowContext(ctx, `WITH next AS (
 SELECT q.call_id,q.device_id FROM `+nativeRingQueue(direct)+` q
 JOIN native_push_devices d ON d.id=q.device_id
 WHERE q.next_attempt_at<=now() AND q.expires_at>now() AND q.attempts<3
 AND (($1 AND d.platform='android') OR ($2 AND d.platform='ios'))
 ORDER BY q.next_attempt_at,q.call_id,q.device_id LIMIT 1 FOR UPDATE OF q SKIP LOCKED
 ) UPDATE `+nativeRingQueue(direct)+` q SET attempts=q.attempts+1,next_attempt_at=now()+interval '18 seconds'
 FROM next WHERE q.call_id=next.call_id AND q.device_id=next.device_id
 RETURNING q.call_id,q.device_id,q.attempts`, s.push.firebase != nil, s.push.apple != nil).
		Scan(&job.call, &job.device, &job.attempt)
	return job, err
}

func (s *server) deliverGroupRingPush(ctx context.Context, job nativeGroupRingPushJob) error {
	return s.sendNativeRingIfCurrent(ctx, job, false, s.authorizedGroupRingPush)
}

func (s *server) authorizedGroupRingPush(ctx context.Context, job nativeGroupRingPushJob) (nativePushMessage, int64, bool, error) {
	var n nativePushMessage
	n.kind = "gcall"
	var digest string
	var ciphertext []byte
	var revision int64
	var start, end *int
	var zone *string
	// The pending row is only a wakeup. Immediately before sending, check both
	// admissions, the original ring, room access and the current device lease.
	err := s.db.QueryRowContext(ctx, `SELECT d.platform,coalesce(d.apns_environment,''),d.token_id,d.token_ciphertext,
 d.revision,d.updated_at,c.room_id,c.id,c.kind,c.ring_by,c.ring_version,a.id,least(q.expires_at,c.ring_until,c.expires_at),
 coalesce((p.extras->>'notifSound')::boolean,true),d.quiet_start,d.quiet_end,d.quiet_timezone
 FROM native_group_ring_push_outbox q JOIN native_group_calls c ON c.id=q.call_id
 JOIN rooms r ON r.id=c.room_id
 JOIN native_group_call_members g ON g.call_id=c.id AND g.account_id=c.ring_by AND g.attempt_id=c.ring_version
 JOIN native_push_devices d ON d.id=q.device_id AND d.revision=q.device_revision
 JOIN accounts a ON a.id=d.account_id
 JOIN sessions se ON se.token_hash=d.session_hash AND se.account_id=a.id
 LEFT JOIN native_settings p ON p.account_id=a.id
 WHERE q.call_id=$1 AND q.device_id=$2 AND q.attempts=$3 AND q.expires_at>now()
 AND c.ring_until>now() AND c.expires_at>now() AND a.id<>c.ring_by AND a.presence<>'dnd'
 AND se.revoked_at IS NULL AND se.expires_at>now() AND `+nativeGroupCallMemberLive+" AND "+
		nativeRoomVisible("g.account_id")+" AND "+nativeRoomVisible("a.id")+`
 AND NOT EXISTS(SELECT 1 FROM native_room_mutes m WHERE m.room_id=r.id AND m.account_id=a.id AND m.muted_until>now())
 AND NOT EXISTS(SELECT 1 FROM native_group_call_members x JOIN sessions xs ON xs.token_hash=x.session_hash
   AND xs.account_id=x.account_id AND xs.revoked_at IS NULL AND xs.expires_at>now()
   WHERE x.call_id=c.id AND x.account_id=a.id AND x.seen_at>now()-interval '45 seconds')`, job.call, job.device, job.attempt).
		Scan(&n.platform, &n.environment, &digest, &ciphertext, &revision, &n.registrationUpdatedAt, &n.room, &n.callID, &n.callMode, &n.ringBy, &n.ringAttempt,
			&n.recipient, &n.expiresAt, &n.sound, &start, &end, &zone)
	if errors.Is(err, sql.ErrNoRows) {
		return n, 0, false, nil
	}
	if err != nil {
		return n, 0, false, err
	}
	if start != nil && end != nil && zone != nil {
		hours := nativeDeviceQuietHours{StartMinute: *start, EndMinute: *end, TimeZone: *zone}
		if hours.active(time.Now()) {
			return n, 0, false, nil
		}
	}
	token, ok := s.openNativePushToken(ciphertext, digest)
	if !ok {
		return n, 0, false, nil
	}
	n.token = token
	return n, revision, true, nil
}

// A provider credential refresh can outlast the ring or overlap a quiet-hours,
// mute or access change. Read the exact claimed attempt again before dispatch.
func (s *server) sendNativeRingIfCurrent(ctx context.Context, job nativeGroupRingPushJob, direct bool,
	authorize func(context.Context, nativeGroupRingPushJob) (nativePushMessage, int64, bool, error)) error {
	n, revision, ready, err := authorize(ctx, job)
	if err != nil {
		return err
	}
	if !ready {
		return s.finishNativeRingPush(ctx, job, nativePushResult{}, direct)
	}
	bound := n
	n.refreshDeliveryPolicy = func(ctx context.Context) (nativePushMessage, bool, error) {
		latest, rev, eligible, err := authorize(ctx, job)
		return latest, eligible && rev == revision && latest.platform == bound.platform &&
			latest.environment == bound.environment && latest.recipient == bound.recipient &&
			latest.room == bound.room && latest.callID == bound.callID &&
			latest.kind == bound.kind && latest.callMode == bound.callMode &&
			latest.ringBy == bound.ringBy && latest.ringAttempt == bound.ringAttempt, err
	}
	result := s.push.sendMessage(ctx, n)
	if result.unregistered {
		if err := s.pruneNativePushToken(ctx, job.device, revision, n.registrationUpdatedAt, result.invalidatedAt); err != nil {
			return err
		}
	}
	return s.finishNativeRingPush(ctx, job, result, direct)
}

func (s *server) finishNativeRingPush(ctx context.Context, job nativeGroupRingPushJob, result nativePushResult, direct bool) error {
	if result.retry && job.attempt < 3 {
		seconds := nativePushRetrySeconds(result, 2*(1<<(job.attempt-1)))
		_, err := s.db.ExecContext(ctx, `UPDATE `+nativeRingQueue(direct)+`
 SET next_attempt_at=least(expires_at,clock_timestamp()+make_interval(secs=>$4)) WHERE call_id=$1 AND device_id=$2 AND attempts=$3`,
			job.call, job.device, job.attempt, seconds)
		return err
	}
	_, err := s.db.ExecContext(ctx, "DELETE FROM "+nativeRingQueue(direct)+" WHERE call_id=$1 AND device_id=$2 AND attempts=$3",
		job.call, job.device, job.attempt)
	return err
}

func (s *server) runNativeRingPushWorker(ctx context.Context, direct bool) {
	for ctx.Err() == nil {
		c, cancel := context.WithTimeout(ctx, 15*time.Second)
		job, err := s.claimNativeRingPush(c, direct)
		if err == nil {
			if direct {
				err = s.deliverDirectRingPush(c, job)
			} else {
				err = s.deliverGroupRingPush(c, job)
			}
		}
		cancel()
		if err == nil {
			continue
		}
		wait := 500 * time.Millisecond
		if !errors.Is(err, sql.ErrNoRows) && ctx.Err() == nil {
			log.Print("native call ring push queue temporarily unavailable")
			wait = 3 * time.Second
		}
		select {
		case <-ctx.Done():
			return
		case <-time.After(wait):
		}
	}
}
