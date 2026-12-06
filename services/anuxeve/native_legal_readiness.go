package main

import (
	"encoding/json"
	"errors"
	"io"
	"os"
	"time"
)

type nativePolicyReadiness struct {
	Version               int      `json:"version"`
	PinnedManifestValid   bool     `json:"pinnedManifestValid"`
	EffectiveNow          bool     `json:"effectiveNow"`
	PublicReleaseReady    bool     `json:"publicReleaseReady"`
	FullDocumentSetReady  bool     `json:"fullDocumentSetReady"`
	CheckoutPolicyReady   bool     `json:"checkoutPolicyDocumentsReady"`
	PublicPolicyVersion   string   `json:"publicPolicyVersion,omitempty"`
	CheckoutPolicyVersion string   `json:"checkoutPolicyVersion,omitempty"`
	MissingDocuments      []string `json:"missingDocuments"`
	Problem               string   `json:"problem,omitempty"`
	PublicationAuthorized bool     `json:"publicationAuthorized"`
}

// Local-only inspection. No policy body, paths, approval references,
// credentials, or rollout claims are returned.
func writeNativePolicyReadiness(output io.Writer, now time.Time) bool {
	out := nativePolicyReadiness{Version: 1, MissingDocuments: []string{}}
	release, effective, err := inspectNativeLegalRelease(os.Getenv(nativeLegalManifestPath), os.Getenv(nativeLegalManifestSHA))
	switch {
	case errors.Is(err, errNativeLegalApprovalMissing):
		out.Problem = "policy_release_approval_missing"
	case errors.Is(err, errNativeLegalApprovalMismatch):
		out.Problem = "policy_release_approval_digest_mismatch"
	case err != nil:
		out.Problem = "policy_release_manifest_unavailable_or_invalid"
	case release == nil:
		out.Problem = "policy_release_not_configured"
	default:
		out.PinnedManifestValid = true
		out.EffectiveNow = !effective.After(now.UTC())
		out.PublicReleaseReady = out.EffectiveNow
		for _, id := range nativeLegalOrder {
			if _, exists := release.Documents[id]; !exists {
				out.MissingDocuments = append(out.MissingDocuments, id)
			}
		}
		out.FullDocumentSetReady = out.EffectiveNow && len(out.MissingDocuments) == 0
		if out.EffectiveNow {
			out.PublicPolicyVersion = release.publicPolicyVersion()
			out.CheckoutPolicyVersion = release.checkoutPolicyVersion()
			out.CheckoutPolicyReady = out.CheckoutPolicyVersion != ""
		}
		switch {
		case !out.EffectiveNow:
			out.Problem = "policy_release_effective_date_pending"
		case !out.FullDocumentSetReady:
			out.Problem = "policy_release_document_set_incomplete"
		}
	}
	return json.NewEncoder(output).Encode(out) == nil && out.FullDocumentSetReady
}
