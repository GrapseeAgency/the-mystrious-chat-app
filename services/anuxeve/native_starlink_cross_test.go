package main

import (
	"strings"
	"testing"
)

func TestCrossStarlinkConsentMatchesExactOwnerAndRevision(t *testing.T) {
	pending := &crossStarlinkConsent{Proposer:"a", State:"pending", Actor:"a", Operation:"offer-id", Action:"offer", Revision:1}
	active := &crossStarlinkConsent{Proposer:"a", State:"active", Actor:"b", Operation:"accept-id", Action:"accept", Revision:2}
	revoked := &crossStarlinkConsent{Proposer:"a", State:"revoked", Actor:"a", Operation:"revoke-id", Action:"revoke", Revision:3}
	for _, c := range []struct{
		name string
		row *crossStarlinkConsent
		actor, action, operation string
		expected int64
		want string
		replay bool
	}{
		{"no consent before offer", nil, "b", "accept", "different", 0, "", false},
		{"offer does not activate", nil, "a", "offer", "offer-id", 0, "pending", false},
		{"proposer cannot self-approve", pending, "a", "accept", "different", 1, "", false},
		{"other exact owner agrees", pending, "b", "accept", "accept-id", 1, "active", false},
		{"stale expected revision refused", pending, "b", "accept", "accept-id", 0, "", false},
		{"exact accept retry", active, "b", "accept", "accept-id", 1, "active", true},
		{"not same actor or decision", active, "a", "accept", "accept-id", 1, "", false},
		{"proposer may revoke", active, "a", "revoke", "revoke-id", 2, "revoked", false},
		{"other owner may revoke", active, "b", "revoke", "revoke-id", 2, "revoked", false},
		{"delayed accept after withdrawal", revoked, "b", "accept", "accept-id", 1, "", false},
		{"no reopening an exact withdrawn pair", revoked, "a", "offer", "fresh", 3, "", false},
	} {
		t.Run(c.name,func(t *testing.T){
			state,replay:=crossStarlinkTransition(c.row,c.actor,c.action,c.operation,c.expected)
			if state!=c.want||replay!=c.replay{t.Fatalf("got (%q,%t), want (%q,%t)",state,replay,c.want,c.replay)}
		})
	}
}

func TestCrossStarlinkAudienceUsesBothOriginalStoryPredicates(t *testing.T) {
	query:=crossAudience("src","s")
	for _,required:=range []string{
		"src.author_id<>s.author_id","src.expires_at>clock_timestamp()","s.expires_at>clock_timestamp()",
		"src.author_id=s.author_id","s.author_id=src.author_id",
		"src.author_id=$1","s.author_id=$1","f.owner_id=src.author_id","f.owner_id=s.author_id",
		"NOT anuxeve_account_erasure_in_progress(src.author_id)","NOT anuxeve_account_erasure_in_progress(s.author_id)",
	}{
		if !strings.Contains(query,required){t.Fatalf("missing audience guard %q",required)}
	}
	if strings.Count(query,"NOT EXISTS(SELECT 1 FROM blocks")!=4{
		t.Fatal("require mutual blocks for both reciprocal authors and both viewer audiences")
	}
}
