import Foundation
import CoreFoundation

// These are versioned visual projections, not records of a person's activities.
struct ProfileTreeSpace: Decodable, Equatable, Sendable {
    let convention: String, unit: String, origin: String, localBasis: String
}
struct ProfileTreeMount: Decodable, Sendable {
    let along: Double, azimuthRad: Double
    var valid: Bool { along.isFinite && (0...1).contains(along) && azimuthRad.isFinite && azimuthRad >= 0 && azimuthRad < 2 * .pi }
}
struct ProfileTreeStem: Decodable, Sendable {
    let key: String, parent: String?
    let site: Int, lengthQ: Int, radiusQ: Int, angleMilliTurns: Int
    let parentAlong: Double, localDirection: [Double], lengthM: Double, baseRadiusM: Double, tipRadiusM: Double
}
struct ProfileTreeLeaf: Decodable, Sendable {
    let key: String, stem: String, side: Int, areaQ: Int, autumnPigmentQ: Int, mount: ProfileTreeMount
}
struct ProfileTreeAdornment: Decodable, Sendable {
    let key: String, stem: String, kind: String, mount: ProfileTreeMount
}
struct ProfileTreeFrame: Decodable, Sendable {
    let version: Int, space: ProfileTreeSpace, sceneKey: String, scopeKey: String, transition: String, season: String
    let stems: [ProfileTreeStem], leaves: [ProfileTreeLeaf], flowers: [ProfileTreeAdornment], birds: [ProfileTreeAdornment], habitat: [ProfileTreeAdornment]

    func sharesRenderScope(with other: Self) -> Bool { sceneKey == other.sceneKey && scopeKey == other.scopeKey }
    // A shared key is not permission to blend across an altered attachment or across a different audience.
    // Render only incoming keys. A missing old leaf is not an instruction to animate a fall.
    private struct Attachment: Equatable {
        let kind: String, parent: String?, site: Int, along: Double, angle: Double, axes: [Double]?
    }
    private func attachments() -> [String: Attachment] {
        var output: [String: Attachment] = [:]
        for s in stems { output[s.key] = Attachment(kind:"wood", parent:s.parent, site:s.site, along:s.parentAlong, angle:0, axes:s.localDirection) }
        for l in leaves { output[l.key] = Attachment(kind:"leaf", parent:l.stem, site:l.side, along:l.mount.along, angle:l.mount.azimuthRad, axes:nil) }
        for m in flowers + birds + habitat {
            let kind = (m.kind == "chick" || m.kind == "fledgling") ? "brood" : m.kind
            output[m.key] = Attachment(kind:kind, parent:m.stem, site:0, along:m.mount.along, angle:m.mount.azimuthRad, axes:nil)
        }
        return output
    }
    func canInterpolate(from previous: Self) -> Bool {
        guard sharesRenderScope(with: previous) else { return false }
        let old = previous.attachments()
        return attachments().allSatisfy { entry in old[entry.key].map { $0 == entry.value } ?? true }
    }
}
struct ProfileTreeConsent: Decodable, Sendable {
    let active: Bool, revision: Int64, policyVersion: Int, canEnroll: Bool
}
enum ProfileTreeAccessError: Error { case notConfirmed }

enum ProfileTreeWire {
    static func hex(_ text: String, size: Int) -> Bool {
        let s = text.utf8
        return s.count == size && s.allSatisfy { (48...57).contains($0) || (97...102).contains($0) }
    }
    static func identifier(_ text: String) -> Bool {
        let s = text.utf8
        return (1...128).contains(s.count) && s.allSatisfy {
            (48...57).contains($0) || (65...90).contains($0) || (97...122).contains($0) || $0 == 45 || $0 == 95
        }
    }

    // JSONDecoder normally ignores unknown fields. Reject unrecognized shapes on this privacy boundary;
    // for example, an accidentally serialized caption must not silently become part of a frame payload.
    private static func uniqueMembers(_ data: Data) throws {
        // Foundation otherwise collapses duplicate keys. This bounded scan enforces unambiguous canonical
        // member names; JSONSerialization and JSONDecoder still validate the entire value grammar.
        let b = [UInt8](data)
        struct Level { let object: Bool; var names: Set<String> = [] }
        var stack: [Level] = [], i = 0
        while i < b.count {
            switch b[i] {
            case 123,91:
                guard stack.count < 8 else { throw ProfileTreeAccessError.notConfirmed }
                stack.append(Level(object: b[i] == 123))
            case 125,93:
                guard let last = stack.popLast(), last.object == (b[i] == 125) else { throw ProfileTreeAccessError.notConfirmed }
            case 34:
                i += 1; let start = i
                while i < b.count && b[i] != 34 { if b[i] == 92 { i += 1 }; i += 1 }
                guard i < b.count else { throw ProfileTreeAccessError.notConfirmed }
                var j = i + 1
                while j < b.count && (b[j] == 32 || b[j] == 9 || b[j] == 10 || b[j] == 13) { j += 1 }
                if j < b.count && b[j] == 58 {
                    guard (1...32).contains(i-start), let at = stack.indices.last, stack[at].object,
                          b[start..<i].allSatisfy({ (48...57).contains($0) || (65...90).contains($0) || (97...122).contains($0) }),
                          let key = String(bytes:b[start..<i],encoding:.ascii), stack[at].names.insert(key).inserted else {
                        throw ProfileTreeAccessError.notConfirmed
                    }
                }
            default: break
            }
            i += 1
        }
        guard stack.isEmpty else { throw ProfileTreeAccessError.notConfirmed }
    }
    private typealias Object = [String: Any]
    private static func object(_ value: Any?, keys: Set<String>, optional: Set<String> = []) throws -> Object {
        guard let obj = value as? Object, keys.isSubset(of: Set(obj.keys)), Set(obj.keys).isSubset(of: keys.union(optional)) else {
            throw ProfileTreeAccessError.notConfirmed
        }
        return obj
    }
    private static func checkShapes(_ bytes: Data) throws {
        let root = try object(JSONSerialization.jsonObject(with: bytes), keys: ["version","space","sceneKey","scopeKey","transition","season","stems","leaves","flowers","birds","habitat"])
        _ = try object(root["space"], keys: ["convention","unit","origin","localBasis"])
        let mounts: Set<String> = ["along","azimuthRad"]
        let stemKeys: Set<String> = ["key","site","lengthQ","radiusQ","angleMilliTurns","parentAlong","localDirection","lengthM","baseRadiusM","tipRadiusM"]
        let leafKeys: Set<String> = ["key","stem","side","areaQ","autumnPigmentQ","mount"]
        let markKeys: Set<String> = ["key","stem","kind","mount"]
        guard let stems = root["stems"] as? [Any], (1...384).contains(stems.count) else { throw ProfileTreeAccessError.notConfirmed }
        for stem in stems { _ = try object(stem, keys: stemKeys, optional: ["parent"]) }
        for (name, cap) in [("leaves",stems.count * 2), ("flowers",32), ("birds",32), ("habitat",2)] {
            guard let rows = root[name] as? [Any], rows.count <= cap else { throw ProfileTreeAccessError.notConfirmed }
            for row in rows {
                let entry = try object(row, keys: name == "leaves" ? leafKeys : markKeys)
                _ = try object(entry["mount"], keys: mounts)
            }
        }
    }
    // Optional sidecar only. A malformed one must not reject or mark a replayable connection result.
    static func directResidentScope(_ bytes: Data, kind: String, scene: String, from: String) -> String? {
        guard bytes.count <= 8192, (kind == "accepted" || kind == "removed"),
              hex(scene,size:24), hex(from,size:24) else { return nil }
        struct Packet: Decodable { struct Cause: Decodable { let version: Int }; let treeResidentReceipt: Cause }
        do {
            try uniqueMembers(bytes)
            let root = try JSONSerialization.jsonObject(with: bytes) as? [String: Any]
            let c = try object(root?["treeResidentReceipt"], keys:["version","eventKey","kind","sceneKey","fromScopeKey","toScopeKey"])
            guard try JSONDecoder().decode(Packet.self,from:bytes).treeResidentReceipt.version == 1,
                  let version = c["version"] as? NSNumber, CFGetTypeID(version) != CFBooleanGetTypeID(), version.stringValue == "1",
                  let key = c["eventKey"] as? String, hex(key,size:24),
                  c["kind"] as? String == kind, c["sceneKey"] as? String == scene,
                  c["fromScopeKey"] as? String == from, let to = c["toScopeKey"] as? String,
                  to != from, hex(to,size:24) else { return nil }
            return to
        } catch { return nil }
    }
    static func residentProofHeader(_ value: String) -> Bool {
        guard value.utf8.count <= 44 else { return false }
        let parts = value.split(separator:".",omittingEmptySubsequences:false)
        return parts.count == 2 && (1...19).contains(parts[0].utf8.count) && parts[0].utf8.first != 48 &&
            parts[0].utf8.allSatisfy { (48...57).contains($0) } && hex(String(parts[1]),size:24)
    }
    static func consent(_ bytes: Data) throws -> ProfileTreeConsent {
        guard !bytes.isEmpty, bytes.count <= 4096 else { throw ProfileTreeAccessError.notConfirmed }
        try uniqueMembers(bytes)
        _ = try object(JSONSerialization.jsonObject(with: bytes), keys: ["active","revision","policyVersion","canEnroll"])
        let c = try JSONDecoder().decode(ProfileTreeConsent.self, from: bytes)
        guard c.policyVersion == 1, c.revision >= 0, c.revision <= (Int64(1) << 62),
              !c.active || c.revision > 0 else { throw ProfileTreeAccessError.notConfirmed }
        return c
    }
    static func frame(_ bytes: Data, visitor: Bool) throws -> ProfileTreeFrame {
        guard !bytes.isEmpty, bytes.count <= 512*1024 else { throw ProfileTreeAccessError.notConfirmed }
        try uniqueMembers(bytes)
        try checkShapes(bytes)
        let f = try JSONDecoder().decode(ProfileTreeFrame.self, from: bytes)
        guard f.version == 1,
              f.space == ProfileTreeSpace(convention: "gltf-rh-y-up", unit: "meter", origin: "root-collar", localBasis: "shortest-arc:+Y-to-direction"),
              f.transition == "current-grants-only-v1", hex(f.sceneKey, size: 24), hex(f.scopeKey, size: 24),
              ["spring","summer","autumn","winter"].contains(f.season),
              !visitor || (f.birds.count == 1 && f.habitat.isEmpty) else { throw ProfileTreeAccessError.notConfirmed }
        var used = Set<String>(), wood = Set<String>(), buds = Set<String>(), blades = Set<String>()
        func fresh(_ key: String) -> Bool { hex(key, size: 24) && used.insert(key).inserted }
        for (i, s) in f.stems.enumerated() {
            guard fresh(s.key), (0...2).contains(s.site), (1...1024).contains(s.lengthQ), (1...4096).contains(s.radiusQ),
                  (0...999).contains(s.angleMilliTurns), s.parentAlong.isFinite, s.localDirection.count == 3,
                  s.localDirection.allSatisfy({ $0.isFinite && abs($0) <= 1.000001 }), s.localDirection[1] > 0,
                  abs(s.localDirection.reduce(0) { $0 + $1 * $1 } - 1) < 1e-6,
                  abs(s.lengthM - Double(s.lengthQ) * 0.0025) < 1e-9,
                  abs(s.baseRadiusM - Double(s.radiusQ) * 0.00040) < 1e-9,
                  s.tipRadiusM > 0, s.tipRadiusM < s.baseRadiusM,
                  abs(s.tipRadiusM - s.baseRadiusM * 0.66) < 1e-9 else { throw ProfileTreeAccessError.notConfirmed }
            if i == 0 {
                guard s.parent == nil, s.site == 0, s.parentAlong == 0, s.localDirection == [0,1,0] else { throw ProfileTreeAccessError.notConfirmed }
            } else {
                guard let p = s.parent, wood.contains(p), buds.insert(p + ":" + String(s.site)).inserted,
                      s.site == 0 ? s.parentAlong == 1 : (s.parentAlong > 0 && s.parentAlong < 1) else { throw ProfileTreeAccessError.notConfirmed }
            }
            wood.insert(s.key)
        }
        for leaf in f.leaves {
            guard fresh(leaf.key), wood.contains(leaf.stem), (0...1).contains(leaf.side),
                  blades.insert(leaf.stem + ":" + String(leaf.side)).inserted,
                  (1...64).contains(leaf.areaQ), (0...100).contains(leaf.autumnPigmentQ),
                  leaf.mount.valid else { throw ProfileTreeAccessError.notConfirmed }
        }
        func marks(_ list: [ProfileTreeAdornment], _ kinds: Set<String>) -> Bool {
            list.allSatisfy { fresh($0.key) && wood.contains($0.stem) && kinds.contains($0.kind) && $0.mount.valid }
        }
        guard marks(f.flowers, ["story-flower"]), marks(f.birds, ["resident-bird"]),
              marks(f.habitat, ["nest","chick","fledgling"]) else { throw ProfileTreeAccessError.notConfirmed }
        if !f.habitat.isEmpty {
            guard !visitor, f.birds.count >= 2, f.habitat.first?.kind == "nest",
                  f.habitat.count == 1 || ["chick","fledgling"].contains(f.habitat[1].kind) else { throw ProfileTreeAccessError.notConfirmed }
        }
        return f
    }
}
