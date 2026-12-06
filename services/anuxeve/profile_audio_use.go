package main

import (
	"crypto/sha256"
	"encoding/hex"
	"net/http"
)

// This receipt is emitted only after the exact current profile asset and its
// audience have passed the same signed read as the audio itself.
func respondProfileAudio(w http.ResponseWriter,r *http.Request,viewer,subject,asset,kind string,wav []byte){
	w.Header().Set("Cache-Control","private, no-store")
	w.Header().Set("Vary","Authorization")
	w.Header().Set("X-Content-Type-Options","nosniff")
	w.Header().Set("Content-Security-Policy","default-src 'none'; sandbox")
	if r.URL.Query().Get("audioProof")=="1"{
		sum:=sha256.Sum256(wav)
		respond(w,http.StatusOK,map[string]any{"version":1,"viewerId":viewer,"subjectId":subject,"assetId":asset,
			"kind":kind,"bytes":len(wav),"sha256":hex.EncodeToString(sum[:]),"validForMs":6000})
		return
	}
	w.Header().Set("Content-Type","audio/wav")
	w.WriteHeader(http.StatusOK)
	_,_=w.Write(wav)
}
