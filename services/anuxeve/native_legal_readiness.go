package main

import (
	"encoding/json"
	"errors"
	"io"
	"time"
)

type nativePolicyReadiness struct {
	Version               int      `json:"version"`
	PublicReleaseReady    bool     `json:"publicReleaseReady"`
	FullDocumentSetReady  bool     `json:"fullDocumentSetReady"`
	CheckoutPolicyReady   bool     `json:"checkoutPolicyDocumentsReady"`
	MissingDocuments      []string `json:"missingDocuments"`
	Problem               string   `json:"problem,omitempty"`
	PublicationAuthorized bool     `json:"publicationAuthorized"`
}

// Local-only inspection. No policy body, paths, approval references,
// credentials, or rollout claims are returned.
func writeNativePolicyReadiness(output io.Writer, now time.Time) bool {
	out := nativePolicyReadiness{Version: 1, MissingDocuments: []string{}}
	release, err := loadConfiguredNativeLegalRelease(now)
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
		out.PublicReleaseReady = true
		for _, id := range nativeLegalOrder {
			if _, exists := release.Documents[id]; !exists {
				out.MissingDocuments = append(out.MissingDocuments, id)
			}
		}
		out.FullDocumentSetReady = len(out.MissingDocuments) == 0
		out.CheckoutPolicyReady = release.checkoutPolicyVersion() != ""
		if !out.FullDocumentSetReady {
			out.Problem = "policy_release_document_set_incomplete"
		}
	}
	return json.NewEncoder(output).Encode(out) == nil && out.FullDocumentSetReady
}
