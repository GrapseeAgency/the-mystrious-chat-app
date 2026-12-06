package main

import (
	"encoding/hex"
	"net/http"
	"strings"
	"time"
	"unicode/utf8"
)

func validCommunityID(raw string) bool {
	if len(raw) != 32 || raw != strings.ToLower(raw) {
		return false
	}
	_, err := hex.DecodeString(raw)
	return err == nil
}

func (s *server) nativeCommunityReview(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	id := r.PathValue("community")
	if !validCommunityID(id) {
		return fail(http.StatusNotFound, "Community unavailable.")
	}
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	entry, err := lockCommunity(ctx, tx, r, owner, id)
	if err != nil {
		return err
	}
	if !oneOf(entry.State, "joined", "invited") {
		return fail(http.StatusNotFound, "Community unavailable.")
	}
	membership, err := membershipAt(ctx, tx, owner)
	if err != nil {
		return err
	}
	eligible := !entry.Premium || membership.Premium
	deadline := time.Time{}
	if entry.Premium && eligible {
		deadline, err = nativePaidBenefitUntil(ctx, tx, owner, false)
		if err != nil {
			return err
		}
		eligible = deadline.After(time.Now())
	} else if entry.LegacyOnly {
		deadline, err = legacyLoungeAccessUntil(ctx, tx, owner, entry)
		if err != nil {
			return err
		}
		if !deadline.After(time.Now()) {
			return fail(http.StatusNotFound, "Community unavailable.")
		}
	}
	mentions := false
	reports := false
	role := ""
	if eligible && entry.State == "joined" {
		mentions, err = nativeCommunityMentionAvailable(ctx, tx)
		if err != nil { return err }
		if mentions {
			stage,e:=nativeMentionStage(ctx,tx,false);if e!=nil{return e}
			deadline,e:=nativeMentionsEntitlement(ctx,tx,owner,stage);if e!=nil{return e}
			mentions=deadline.After(time.Now())
		}
		reports, err = nativeCommunityReviewReady(ctx, tx)
		if err != nil { return err }
		if reports {
			role, err = nativeCommunityReviewRole(ctx, tx, owner, entry)
			if err != nil { return err }
		}
	}
	if err := tx.Commit(); err != nil {
		return err
	}
	reviewMillis := int64(30000)
	if (entry.Premium || entry.LegacyOnly) && eligible {
		reviewMillis = min(reviewMillis, time.Until(deadline).Milliseconds())
		if reviewMillis <= 0 {
			if entry.LegacyOnly {
				return fail(http.StatusNotFound, "Community unavailable.")
			}
			eligible, mentions, reports, role = false, false, false, ""
			reviewMillis = 30000 // management-only response, no participation grant
		}
	}
	respond(w, 200, map[string]any{
		"reviewForMillis": reviewMillis,
		"reviewVersion": 1, "ownerId": owner, "community": entry,
		"canParticipate": eligible && entry.State == "joined",
		"mentionsAvailable": mentions,
        "reportsAvailable": reports,
        "reviewRole": role,
		"canAccept": !entry.LegacyOnly && eligible && entry.State == "invited" && entry.Role == "member",
		"canManage": entry.Role == "owner" && entry.State == "joined",
	})
	return nil
}

func (s *server) nativeCommunityInviteCandidates(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	id := r.PathValue("community")
	after := r.URL.Query().Get("after")
	query := strings.TrimSpace(r.URL.Query().Get("q"))
	if !validCommunityID(id) || (after != "" && !nativeCursorID.MatchString(after)) || utf8.RuneCountInString(query) > 64 {
		return fail(http.StatusBadRequest, "Invalid invite search.")
	}
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	entry, err := lockCommunity(ctx, tx, r, owner, id)
	if err != nil {
		return err
	}
	if entry.LegacyOnly || entry.Role != "owner" || entry.State != "joined" {
		return fail(http.StatusForbidden, "Community owner required.")
	}
	if err := communityAccess(ctx, tx, owner, entry); err != nil {
		return err
	}
	tierEligibility := "(EXISTS(SELECT 1 FROM membership_grants g WHERE g.account_id=a.id AND g.kind IN ('pro','elite','legacy') AND g.issued_at<=now() AND (g.expires_at IS NULL OR g.expires_at>now()) AND (g.revoked_at IS NULL OR g.revoked_at>now())))"
	if inStoreReviewContext(ctx) {
		tierEligibility = "(EXISTS(SELECT 1 FROM membership_grants g WHERE g.account_id=a.id AND g.kind='legacy' AND g.issued_at<=now() AND (g.revoked_at IS NULL OR g.revoked_at>now())) OR EXISTS(SELECT 1 FROM native_store_review_memberships m WHERE m.account_id=a.id AND m.tier IS NOT NULL AND m.expires_at>clock_timestamp()))"
	}
	rows, err := tx.QueryContext(ctx, `SELECT a.id,a.name,a.username FROM connections c
		JOIN accounts a ON a.id=CASE WHEN c.low_id=$1 THEN c.high_id ELSE c.low_id END
		WHERE c.state='accepted' AND $1 IN(c.low_id,c.high_id) AND a.id COLLATE "C">$3
		AND (strpos(lower(a.name),lower($4))>0 OR strpos(lower(a.username),lower(ltrim($4,'@')))>0 OR $4='')
		AND NOT EXISTS(SELECT 1 FROM community_members m
			WHERE m.community_id=$2 AND m.account_id=a.id AND m.state IN('joined','invited'))
		AND NOT EXISTS(SELECT 1 FROM blocks b WHERE
			(b.blocker=$1 AND b.blocked=a.id) OR (b.blocked=$1 AND b.blocker=a.id))
		AND (NOT $5 OR `+tierEligibility+`)
		ORDER BY a.id COLLATE "C" LIMIT 51`, owner, id, after, query, entry.Premium)
	if err != nil {
		return err
	}
	type inviteCandidate struct {
		ID       string `json:"id"`
		Name     string `json:"name"`
		Username string `json:"username"`
	}
	candidates := []inviteCandidate{}
	for rows.Next() {
		var candidate inviteCandidate
		if err := rows.Scan(&candidate.ID, &candidate.Name, &candidate.Username); err != nil {
			rows.Close()
			return err
		}
		candidates = append(candidates, candidate)
	}
	if err := rows.Err(); err != nil {
		rows.Close()
		return err
	}
	if err := rows.Close(); err != nil {
		return err
	}
	var next any
	if len(candidates) > 50 {
		candidates = candidates[:50]
		next = candidates[49].ID
	}
	if err := tx.Commit(); err != nil {
		return err
	}
	respond(w, 200, map[string]any{
		"candidateVersion": 1, "ownerId": owner, "communityId": id,
		"query": query, "after": after, "candidates": candidates, "nextCursor": next,
	})
	return nil
}
