import CommonCrypto
import CryptoKit
import Foundation
import Security

struct PulseDevicePreferenceBackup: Codable, Equatable, Sendable {
    let motion: String
    let textSize: String
    let contrast: Bool
    let photoDownload: String
    let photoQuality: String

    func validate() throws {
        guard ["standard", "gentle", "still"].contains(motion),
              ["system", "larger", "largest"].contains(textSize),
              ["any", "unmetered", "manual"].contains(photoDownload),
              ["saver", "balanced", "detail"].contains(photoQuality) else {
            throw PulseDeviceBackup.Failure.invalid
        }
    }
}

/// Android/iOS ANUXDEV1: authenticated fixed header, 16-byte random salt,
/// 12-byte random nonce, AES-256-GCM and 600k PBKDF2-HMAC-SHA256 rounds.
/// No remotely supplied parameters or non-preference data are accepted.
enum PulseDeviceBackup {
    enum Failure: Error { case invalid, authentication, key, random }
    static let limit = 8192
    private static let magic = Data("ANUXDEV1".utf8)
    private static let fixedHeaderLength = 36
    private static let expected = Set(["motion", "textSize", "contrast", "photoDownload", "photoQuality"])

    static func acceptable(_ phrase: String) -> Bool {
        let normalized = phrase.precomposedStringWithCanonicalMapping
        return normalized.unicodeScalars.count >= 12 && normalized.utf8.count <= 256 &&
            !normalized.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
    }

    static func seal(_ source: PulseDevicePreferenceBackup, phrase: String) throws -> Data {
        try source.validate()
        let salt = try random(16)
        let nonce = try random(12)
        let header = magic + salt + nonce
        let key = try derive(phrase, salt: salt)
        let box = try AES.GCM.seal(JSONEncoder().encode(source), using: key,
            nonce: AES.GCM.Nonce(data: nonce), authenticating: header)
        return header + box.ciphertext + box.tag
    }

    static func hasSupportedEnvelope(_ file: Data) -> Bool {
        ((fixedHeaderLength + 17)...limit).contains(file.count) && file.prefix(8) == magic
    }

    static func open(_ file: Data, phrase: String) throws -> PulseDevicePreferenceBackup {
        guard hasSupportedEnvelope(file) else { throw Failure.invalid }
        let header = Data(file.prefix(fixedHeaderLength))
        let key = try derive(phrase, salt: Data(header[8..<24]))
        let nonce = try AES.GCM.Nonce(data: header[24..<36])
        let box = try AES.GCM.SealedBox(nonce: nonce, ciphertext: file[fixedHeaderLength..<(file.count - 16)], tag: file.suffix(16))
        var plaintext: Data
        do { plaintext = try AES.GCM.open(box, using: key, authenticating: header) }
        catch CryptoKitError.authenticationFailure { throw Failure.authentication }
        defer { plaintext.resetBytes(in: 0..<plaintext.count) }
        guard let object = try JSONSerialization.jsonObject(with: plaintext) as? [String: Any],
              Set(object.keys) == expected else { throw Failure.invalid }
        let backup = try JSONDecoder().decode(PulseDevicePreferenceBackup.self, from: plaintext)
        try backup.validate()
        return backup
    }

    static func read(_ url: URL) throws -> Data {
        let secured = url.startAccessingSecurityScopedResource()
        defer { if secured { url.stopAccessingSecurityScopedResource() } }
        let file = try FileHandle(forReadingFrom: url)
        defer { try? file.close() }
        var data = Data()
        while data.count <= limit {
            try Task.checkCancellation()
            let chunk = try file.read(upToCount: min(2048, limit + 1 - data.count)) ?? Data()
            if chunk.isEmpty {
                guard hasSupportedEnvelope(data) else { throw Failure.invalid }
                return data
            }
            data.append(chunk)
        }
        throw Failure.invalid
    }

    private static func random(_ count: Int) throws -> Data {
        var result = Data(count: count)
        let status = result.withUnsafeMutableBytes {
            SecRandomCopyBytes(kSecRandomDefault, count, $0.baseAddress!)
        }
        guard status == errSecSuccess else { throw Failure.random }
        return result
    }

    private static func derive(_ phrase: String, salt: Data) throws -> SymmetricKey {
        try Task.checkCancellation()
        guard acceptable(phrase) else { throw Failure.invalid }
        var utf8 = Array(phrase.precomposedStringWithCanonicalMapping.utf8CString)
        defer { for index in utf8.indices { utf8[index] = 0 } }
        var key = Data(count: 32)
        defer { key.resetBytes(in: 0..<key.count) }
        let status = utf8.withUnsafeBufferPointer { password in
            salt.withUnsafeBytes { (saltBytes: UnsafeRawBufferPointer) in
                key.withUnsafeMutableBytes { (keyBytes: UnsafeMutableRawBufferPointer) in
                    CCKeyDerivationPBKDF(CCPBKDFAlgorithm(kCCPBKDF2), password.baseAddress, password.count - 1,
                        saltBytes.bindMemory(to: UInt8.self).baseAddress, saltBytes.count,
                        CCPseudoRandomAlgorithm(kCCPRFHmacAlgSHA256), 600_000,
                        keyBytes.bindMemory(to: UInt8.self).baseAddress, keyBytes.count)
                }
            }
        }
        try Task.checkCancellation()
        guard status == kCCSuccess else { throw Failure.key }
        return SymmetricKey(data: key)
    }
}
