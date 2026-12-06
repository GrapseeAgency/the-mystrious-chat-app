package main

import (
	"net/netip"
	"os"
	"strconv"
	"strings"
)

func turnConfig() ([]string, string) {
	urls, secret, issue := checkedTurnConfig()
	if issue != "" {
		return nil, ""
	}
	return urls, secret
}

func checkedTurnConfig() ([]string, string, string) {
	secret := os.Getenv("ANUXEVE_TURN_SECRET")
	if len(secret) < 32 || strings.TrimSpace(secret) != secret ||
		strings.ContainsAny(secret, "\r\n\x00") {
		return nil, "", "turn_secret_missing_or_invalid"
	}
	specs := strings.Split(os.Getenv("ANUXEVE_TURN_URLS"), ",")
	if len(specs) > 4 {
		return nil, "", "turn_urls_missing_or_invalid"
	}
	for i, raw := range specs {
		specs[i] = strings.TrimSpace(raw)
		if !validNativeTurnURL(specs[i]) {
			return nil, "", "turn_urls_missing_or_invalid"
		}
	}
	return specs, secret, ""
}

// RFC 7065 TURN URIs are not hierarchical. Accept the native clients' UDP,
// TCP and TLS-over-TCP subset; reject credentials, paths and extra parameters.
func validNativeTurnURL(value string) bool {
	if value == "" || len(value) > 256 {
		return false
	}
	scheme, target, found := strings.Cut(value, ":")
	if !found || (scheme != "turn" && scheme != "turns") {
		return false
	}
	address, transport, hasTransport := strings.Cut(target, "?")
	if hasTransport && transport != "transport=tcp" && (scheme != "turn" || transport != "transport=udp") {
		return false
	}
	var host, port string
	var hasPort bool
	if strings.HasPrefix(address, "[") {
		end := strings.IndexByte(address, ']')
		if end < 0 {
			return false
		}
		host = address[1:end]
		ip, err := netip.ParseAddr(host)
		if err != nil || !ip.Is6() || ip.Zone() != "" {
			return false
		}
		suffix := address[end+1:]
		if suffix != "" {
			port, hasPort = strings.CutPrefix(suffix, ":")
			if !hasPort {
				return false
			}
		}
	} else {
		host, port, hasPort = strings.Cut(address, ":")
		if !nativeTurnDNSHost(host) {
			return false
		}
	}
	if !hasPort {
		return true
	}
	if len(port) < 1 || len(port) > 5 {
		return false
	}
	for _, ch := range port {
		if ch < '0' || ch > '9' {
			return false
		}
	}
	n, err := strconv.ParseUint(port, 10, 16)
	return err == nil && n > 0
}

func nativeTurnDNSHost(host string) bool {
	if ip, err := netip.ParseAddr(host); err == nil {
		return ip.Is4()
	}
	host = strings.TrimSuffix(host, ".")
	if host == "" || len(host) > 253 {
		return false
	}
	for _, label := range strings.Split(host, ".") {
		if label == "" || len(label) > 63 || label[0] == '-' || label[len(label)-1] == '-' {
			return false
		}
		for _, ch := range label {
			if !(ch >= 'a' && ch <= 'z' || ch >= 'A' && ch <= 'Z' ||
				ch >= '0' && ch <= '9' || ch == '-') {
				return false
			}
		}
	}
	return true
}
