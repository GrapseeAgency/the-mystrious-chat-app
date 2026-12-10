package main

import "net/http"

// This is an explicit detail read, not a ranked impression or permission to
// open an arbitrary post ID. The exact quote and original share one authorized snapshot.
func (s *server) updatesQuotedOriginal(w http.ResponseWriter, r *http.Request) error {
	viewer, err := s.updatesActor(w, r)
	if err != nil {
		return err
	}
	quote, original, surface := r.PathValue("post"), r.PathValue("original"), r.URL.Query().Get("surface")
	if !nativeCursorID.MatchString(quote) || !nativeCursorID.MatchString(original) || quote == original {
		return fail(http.StatusNotFound, "Quoted update unavailable.")
	}
	if !oneOf(surface, "feed", "saved") {
		return fail(http.StatusBadRequest, "Choose the reading surface.")
	}
	wrapper, subject := updatesFeedEligible, updatesFeedEligible
	if surface == "saved" {
		// The private Saved collection deliberately survives recommendation feedback.
		// This exception requires a *current save of this quote*, not a self-declared surface.
		wrapper = updatesReadable + " AND EXISTS(SELECT 1 FROM update_signals saved WHERE saved.viewer_id=$1 AND saved.post_id=p.id AND saved.kind='save')"
		subject = updatesReadable
	}
	const projection = `jsonb_build_object('id',p.id,'kind',p.kind,'createdAt',p.created_at,'audience',p.audience,
 'author',` + updatesAuthorProjection + `,'body',p.body,'media',` + updatesProjectedMedia + `)`
	return s.updatesTimedSurface(w, r, viewer, `WITH wrapper AS MATERIALIZED (
 SELECT p.id,p.original_id FROM update_posts p WHERE p.id=$2 AND p.kind='quote' AND p.original_id=$3 AND `+wrapper+`
 ) SELECT jsonb_build_object('viewerId',$1::text,'quoteId',w.id,'originalId',p.id,'surface',$4::text,'source',`+projection+`)
 FROM wrapper w JOIN update_posts p ON p.id=w.original_id JOIN accounts a ON a.id=p.author_id
 WHERE p.kind='post' AND `+subject, quote, original, surface)
}
