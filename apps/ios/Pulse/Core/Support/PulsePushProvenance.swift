import Foundation
import CryptoKit

/// Section 6 - cross-gateway push provenance + retraction identity (pure kernel).
///
/// Mirrors Android's `PushOriginGate` and the server transport's tag format:
///  · a push payload stamped with a FOREIGN gateway's origin must not render
///    or act on this device, even when conversation/user ids collide across
///    deployments; unstamped legacy payloads do not grant action authority;
///  · the per-message APNs collapse id (`pulse-msg-v1/<rec>/<conv>/<msg>`,
///    percent-encoded exactly like JavaScript's encodeURIComponent) is the
///    identity a retraction removes from the delivered tray.
public enum PulsePushProvenance {

    static func normalize(_ origin: String?) -> String? {
        guard let raw = origin?.trimmingCharacters(in: .whitespacesAndNewlines), !raw.isEmpty, raw.utf8.count <= 1024,
              let parts = URLComponents(string: raw), let scheme = parts.scheme?.lowercased(),
              let host = parts.host?.lowercased(), !host.isEmpty, ["http", "https"].contains(scheme),
              parts.user == nil, parts.password == nil, parts.percentEncodedQuery == nil, parts.fragment == nil,
              parts.port.map({ (0...65535).contains($0) }) ?? true else { return nil }
        let authority = host.contains(":") && !host.hasPrefix("[") ? "[" + host + "]" : host
        let port = parts.port.flatMap { value -> String? in
            if (scheme == "https" && value == 443) || (scheme == "http" && value == 80) { return nil }
            return ":\(value)"
        } ?? ""
        var path = parts.percentEncodedPath
        while path.hasSuffix("/") { path.removeLast() }
        // Deployment paths may be case-sensitive even though DNS is not.
        return "\(scheme)://\(authority)\(port)\(path)"
    }

    /// True when the stamped origin is present and does not match the
    /// configured gateway (including the unconfigured case).
    public static func isForeign(stamped: String?, configured: String?) -> Bool {
        guard stamped != nil else { return false }
        return !matches(stamped: stamped, configured: configured)
    }

    /// Mutating a tray item or replying requires an actual origin stamp.
    static func matches(stamped: String?, configured: String?) -> Bool {
        guard let stamped = normalize(stamped), let configured = normalize(configured) else { return false }
        return stamped == configured
    }

    /// The exact character set JavaScript's encodeURIComponent leaves
    /// untouched - the server transport builds collapse ids with it, so the
    /// removal identity must match byte-for-byte.
    private static let uriComponentAllowed = CharacterSet(charactersIn:
        "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_.!~*'()")

    static func encodeURIComponent(_ raw: String) -> String {
        raw.addingPercentEncoding(withAllowedCharacters: uriComponentAllowed) ?? raw
    }

    /// `pulse-msg-v1/<recipient>/<conversation>/<message>` - the same string
    /// the server stamps as the APNs collapse id. Android scopes its tray tag
    /// separately. Nil when any component is blank.
    public static func messageAlertIdentifier(recipient: String, conversationId: String, messageId: String) -> String? {
        let parts = [recipient, conversationId, messageId]
        guard parts.allSatisfy({ !$0.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty }) else { return nil }
        return "pulse-msg-v1/" + parts.map(encodeURIComponent).joined(separator: "/")
    }
}

/// A Go incoming-call alert is a bounded, typed hint. Only a fresh
/// authenticated exact ring receipt can authorize opening its room.
struct PulseNativeCallAlert: Equatable, Sendable {
    let kind:String
    let callId:String
    let roomId:String
    let recipient:String
    let origin:String
    let expires:Date
    var identity:String{
        let bytes=Data([origin,recipient,roomId,kind,callId].joined(separator:"\u{0}").utf8)
        return SHA256.hash(data:bytes).map{String(format:"%02x",$0)}.joined()
    }

    static func isNativeSource(_ source:String?)->Bool {
        source=="go-direct-v1" || source=="go-group-v1"
    }
    private static func gatewayOrigin(_ raw:String?)->String?{
        guard let raw,raw.utf8.count<=512,let url=URLComponents(string:raw),
              url.scheme?.lowercased()=="https",let host=url.host,!host.isEmpty,
              (url.percentEncodedPath.isEmpty||url.percentEncodedPath=="/"),
              url.user==nil,url.password==nil,url.percentEncodedQuery==nil,url.fragment==nil else{return nil}
        return PulsePushProvenance.normalize(raw)
    }
    static func decode(_ data:[AnyHashable:Any],now:Date=Date(),allowExpired:Bool=false)->PulseNativeCallAlert?{
        let source=data["attentionSource"] as? String
        let kind=data["kind"] as? String
        let isGroup=kind == "gcall"
        guard let kind,
              (kind=="call" && source=="go-direct-v1") || (kind=="gcall" && source=="go-group-v1"),
              let call=data["callId"] as? String,call.range(of:"^[a-zA-Z0-9_-]{16,128}$",options:.regularExpression) != nil,
              kind != "call" || call.utf8.count<=64,
              let room=data["conversationId"] as? String,room.range(of:"^[a-zA-Z0-9_-]{1,128}$",options:.regularExpression) != nil,
              let owner=data["recipientUserId"] as? String,owner.range(of:"^[a-zA-Z0-9_-]{1,128}$",options:.regularExpression) != nil,
              let origin=gatewayOrigin(data["origin"] as? String),
              let stamp=data["expiresAt"] as? String,stamp.utf8.count<=64,
              let expiry=PulseFormat.date(stamp),allowExpired || expiry>now,expiry.timeIntervalSince(now)<=120 else{return nil}

        // A group call must name a group room, and only a group call may.
        let namesGroupRoom = room.hasPrefix("g_")
        if namesGroupRoom != isGroup { return nil }
        return PulseNativeCallAlert(kind:kind,callId:call,roomId:room,recipient:owner,origin:origin,expires:expiry)
    }

    func matchesScope(owner:String?,gateway:String?)->Bool{
        owner==recipient && Self.gatewayOrigin(gateway)==origin
    }

    func validFor(owner:String?,gateway:String?,now:Date=Date())->Bool{
        matchesScope(owner:owner,gateway:gateway) && expires>now && expires.timeIntervalSince(now)<=120
    }
}
