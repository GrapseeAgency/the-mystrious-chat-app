import Foundation
import CryptoKit

/// One opaque unresolved operation per account and gateway, outside backups.
/// No support subject, body, or credentials are saved here.
@MainActor
struct PulseSupportOperationJournal {
    let owner: String
    let gateway: URL

    private func location() throws -> (directory: URL, file: URL) {
        let root = try FileManager.default.url(for: .applicationSupportDirectory, in: .userDomainMask,
                                              appropriateFor: nil, create: true)
        let directory = root.appendingPathComponent("support-recovery-v1", isDirectory: true)
        let scope = "\(owner.utf8.count):\(owner)\(gateway.absoluteString)"
        let name = SHA256.hash(data: Data(scope.utf8)).map { String(format: "%02x", $0) }.joined()
        return (directory, directory.appendingPathComponent(name + ".json"))
    }

    func pending() throws -> AnuxeveSupportOperation? {
        let (_, file) = try location()
        let bytes: Data
        do {
            bytes = try Data(contentsOf: file)
        } catch let failure as CocoaError where failure.code == .fileReadNoSuchFile || failure.code == .fileNoSuchFile {
            return nil
        }
        guard bytes.count < 512 else { throw CocoaError(.coderReadCorrupt) }
        let value = try JSONDecoder().decode(AnuxeveSupportOperation.self, from: bytes)
        guard value.valid else { throw CocoaError(.coderReadCorrupt) }
        return value
    }

    func record(_ value: AnuxeveSupportOperation) throws {
        guard value.valid, try pending() == nil else { throw CocoaError(.fileWriteFileExists) }
        let target = try location()
        var directory = target.directory
        let file = target.file
        try FileManager.default.createDirectory(at: directory, withIntermediateDirectories: true,
                                               attributes: [.posixPermissions: 0o700])
        var values = URLResourceValues()
        values.isExcludedFromBackup = true
        try directory.setResourceValues(values)
        try JSONEncoder().encode(value).write(to: file, options: [.atomic, .completeFileProtection])
        let handle = try FileHandle(forWritingTo: file)
        defer { try? handle.close() }
        try handle.synchronize()
        guard try pending() == value else { throw CocoaError(.fileWriteUnknown) }
    }

    func remove(_ value: AnuxeveSupportOperation) throws {
        guard let current = try pending() else { return }
        guard current == value else { throw CocoaError(.fileWriteUnknown) }
        try FileManager.default.removeItem(at: location().file)
    }
}
