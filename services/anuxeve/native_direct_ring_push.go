package main

import (
	"context"
	"database/sql"
	"errors"
	"time"
)

func (s *server) queueNativeDirectRingPush(ctx context.Context, tx *sql.Tx, call string) error {
	if s.push == nil {
		return nil
	}
	_, err := tx.ExecContext(ctx, `INSERT INTO native_direct_ring_push_outbox(call_id,device_id,device_revision,expires_at)
 SELECT c.id,d.id,d.revision,c.expires_at FROM direct_calls c
 JOIN native_push_devices d ON d.account_id=c.callee_id
 JOIN sessions se ON se.token_hash=d.session_hash AND se.account_id=d.account_id
 WHERE c.id=$1 AND c.state='ringing' AND c.native_caller_session IS NOT NULL AND c.expires_at>now()
 AND se.revoked_at IS NULL AND se.expires_at>now()
 AND (($2 AND d.platform='android') OR ($3 AND d.platform='ios' AND d.apns_environment IS NOT NULL))
 ON CONFLICT DO NOTHING`, call, s.push.firebase != nil, s.push.apple != nil)
	return err
}

func (s *server) deliverDirectRingPush(ctx context.Context, job nativeGroupRingPushJob) error {
	var n nativePushMessage
	n.kind = "call"
	var digest string
	var ciphertext []byte
	var revision int64
	var start, end *int
	var zone *string
	err := s.db.QueryRowContext(ctx, `SELECT d.platform,coalesce(d.apns_environment,''),d.token_id,d.token_ciphertext,
 d.revision,d.updated_at,c.room_id,c.id,c.mode,d.account_id,least(q.expires_at,c.expires_at),
 coalesce((p.extras->>'notifSound')::boolean,true),d.quiet_start,d.quiet_end,d.quiet_timezone
 FROM native_direct_ring_push_outbox q JOIN direct_calls c ON c.id=q.call_id
 JOIN rooms r ON r.id=c.room_id
 JOIN native_push_devices d ON d.id=q.device_id AND d.revision=q.device_revision AND d.account_id=c.callee_id
 JOIN accounts a ON a.id=d.account_id
 JOIN sessions se ON se.token_hash=d.session_hash AND se.account_id=d.account_id
 JOIN sessions caller ON caller.token_hash=c.native_caller_session AND caller.account_id=c.caller_id
 LEFT JOIN native_settings p ON p.account_id=d.account_id
 WHERE q.call_id=$1 AND q.device_id=$2 AND q.attempts=$3 AND q.expires_at>now()
 AND c.expires_at>now() AND c.state='ringing' AND a.presence NOT IN ('dnd','invisible')
 AND se.revoked_at IS NULL AND se.expires_at>now() AND caller.revoked_at IS NULL AND caller.expires_at>now()
 AND EXISTS(SELECT 1 FROM connections k WHERE k.low_id=r.low_id AND k.high_id=r.high_id AND k.state='accepted')
 AND `+nativeRoomVisible("a.id")+`
 AND NOT EXISTS(SELECT 1 FROM native_room_mutes m WHERE m.room_id=r.id AND m.account_id=a.id AND m.muted_until>now())`,
		job.call, job.device, job.attempt).Scan(&n.platform, &n.environment, &digest, &ciphertext, &revision, &n.registrationUpdatedAt,
		&n.room, &n.callID, &n.callMode, &n.recipient, &n.expiresAt, &n.sound, &start, &end, &zone)
	if errors.Is(err, sql.ErrNoRows) {
		return s.finishNativeRingPush(ctx, job, false, true)
	}
	if err != nil {
		return err
	}
	if start != nil && end != nil && zone != nil {
		hours := nativeDeviceQuietHours{StartMinute: *start, EndMinute: *end, TimeZone: *zone}
		if hours.active(time.Now()) {
			return s.finishNativeRingPush(ctx, job, false, true)
		}
	}
	token, ok := s.openNativePushToken(ciphertext, digest)
	if !ok {
		return s.finishNativeRingPush(ctx, job, false, true)
	}
	n.token = token
	result := s.push.sendMessage(ctx, n)
	if result.unregistered {
		if err = s.pruneNativePushToken(ctx, job.device, revision, n.registrationUpdatedAt, result.invalidatedAt); err != nil {
			return err
		}
	}
	return s.finishNativeRingPush(ctx, job, result.retry, true)
}
