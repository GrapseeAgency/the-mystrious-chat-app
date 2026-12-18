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


/// A pending public send keeps only its operation ID, never the draft text.
@MainActor
struct PulseGlobalSendJournal {
    let owner: String
    let gateway: URL

    private func location() throws -> (URL, URL) {
        let root = try FileManager.default.url(for: .applicationSupportDirectory, in: .userDomainMask,
                                              appropriateFor: nil, create: true)
        let dir = root.appendingPathComponent("global-send-recovery-v1", isDirectory: true)
        let scope = "\(owner.utf8.count):\(owner)\(gateway.absoluteString)"
        let name = SHA256.hash(data: Data(scope.utf8)).map { String(format: "%02x", $0) }.joined()
        return (dir, dir.appendingPathComponent(name + ".id"))
    }

    func pending() throws -> String? {
        let (_, file) = try location()
        let handle: FileHandle
        do { handle = try FileHandle(forReadingFrom: file) }
        catch let error as CocoaError where error.code == .fileReadNoSuchFile || error.code == .fileNoSuchFile { return nil }
        defer { try? handle.close() }
        guard let bytes = try handle.read(upToCount: 37), bytes.count == 36,
              let value = String(data: bytes, encoding: .utf8), AnuxeveGlobalSendReceipt.validId(value) else {
            throw CocoaError(.coderReadCorrupt)
        }
        return value
    }

    func record(_ id: String) throws {
        guard AnuxeveGlobalSendReceipt.validId(id) else { throw CocoaError(.coderInvalidValue) }
        let existing = try pending()
        if existing == id { return }
        guard existing == nil else { throw CocoaError(.fileWriteFileExists) }
        var (dir, file) = try location()
        try FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true,
                                                attributes: [.posixPermissions: 0o700])
        var values = URLResourceValues()
        values.isExcludedFromBackup = true
        try dir.setResourceValues(values)
        try Data(id.utf8).write(to: file, options: [.atomic, .completeFileProtection])
        let handle = try FileHandle(forWritingTo: file)
        defer { try? handle.close() }
        try handle.synchronize()
        guard try pending() == id else { throw CocoaError(.fileWriteUnknown) }
    }

    func remove(_ id: String) throws {
        guard let existing = try pending() else { return }
        guard existing == id else { throw CocoaError(.fileWriteUnknown) }
        try FileManager.default.removeItem(at: location().1)
    }
}

@MainActor
struct PulseGlobalMembershipJournal {
    let owner: String
    let gateway: URL

    private func location() throws -> (URL, URL) {
        let root = try FileManager.default.url(for: .applicationSupportDirectory, in: .userDomainMask,
                                              appropriateFor: nil, create: true)
        let dir = root.appendingPathComponent("global-membership-recovery-v1", isDirectory: true)
        let scope = "\(owner.utf8.count):\(owner)\(gateway.absoluteString)"
        let name = SHA256.hash(data: Data(scope.utf8)).map { String(format: "%02x", $0) }.joined()
        return (dir, dir.appendingPathComponent(name + ".json"))
    }

    func pending() throws -> GlobalMembershipIntent? {
        let (_, file) = try location()
        let handle: FileHandle
        do { handle = try FileHandle(forReadingFrom: file) }
        catch let error as CocoaError where error.code == .fileReadNoSuchFile || error.code == .fileNoSuchFile { return nil }
        defer { try? handle.close() }
        guard let bytes = try handle.read(upToCount: 1025), (1...1024).contains(bytes.count) else {
            throw CocoaError(.coderReadCorrupt)
        }
        let intent = try JSONDecoder().decode(GlobalMembershipIntent.self, from: bytes)
        guard intent.valid else { throw CocoaError(.coderReadCorrupt) }
        return intent
    }

    func record(_ intent: GlobalMembershipIntent) throws {
        guard intent.valid else { throw CocoaError(.coderInvalidValue) }
        let existing = try pending()
        if existing == intent { return }
        if var existing {
            guard existing.cancelRequested != true, intent.cancelRequested == true else {
                throw CocoaError(.fileWriteFileExists)
            }
            existing.cancelRequested = true
            guard existing == intent else { throw CocoaError(.fileWriteFileExists) }
        }
        var (dir, file) = try location()
        try FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true,
                                                attributes: [.posixPermissions: 0o700])
        var values = URLResourceValues()
        values.isExcludedFromBackup = true
        try dir.setResourceValues(values)
        try JSONEncoder().encode(intent).write(to: file, options: [.atomic, .completeFileProtection])
        let handle = try FileHandle(forWritingTo: file)
        defer { try? handle.close() }
        try handle.synchronize()
        guard try pending() == intent else { throw CocoaError(.fileWriteUnknown) }
    }

    func remove(_ intent: GlobalMembershipIntent) throws {
        guard let existing = try pending() else { return }
        guard existing == intent else { throw CocoaError(.fileWriteUnknown) }
        try FileManager.default.removeItem(at: location().1)
    }
}

@MainActor
struct PulsePriorityRecoveryJournal {
    let owner: String
    let gateway: URL

    private func location() throws -> (URL, URL) {
        let root = try FileManager.default.url(for: .applicationSupportDirectory, in: .userDomainMask,
                                              appropriateFor: nil, create: true)
        let dir = root.appendingPathComponent("priority-contact-recovery-v1", isDirectory: true)
        let scope = "\(owner.utf8.count):\(owner)\(gateway.absoluteString)"
        let name = SHA256.hash(data: Data(scope.utf8)).map { String(format: "%02x", $0) }.joined()
        return (dir, dir.appendingPathComponent(name + ".json"))
    }

    func pending() throws -> PriorityRecoveryIntent? {
        let (_, file) = try location()
        let handle: FileHandle
        do { handle = try FileHandle(forReadingFrom: file) }
        catch let error as CocoaError where error.code == .fileReadNoSuchFile || error.code == .fileNoSuchFile { return nil }
        defer { try? handle.close() }
        guard let bytes = try handle.read(upToCount: 1025), (1...1024).contains(bytes.count) else {
            throw CocoaError(.coderReadCorrupt)
        }
        let intent = try JSONDecoder().decode(PriorityRecoveryIntent.self, from: bytes)
        guard intent.valid else { throw CocoaError(.coderReadCorrupt) }
        return intent
    }

    func record(_ intent: PriorityRecoveryIntent) throws {
        guard intent.valid else { throw CocoaError(.coderInvalidValue) }
        let existing = try pending()
        if existing == intent { return }
        if var existing {
            guard existing.cancelRequested != true, intent.cancelRequested == true else {
                throw CocoaError(.fileWriteFileExists)
            }
            existing.cancelRequested = true
            guard existing == intent else { throw CocoaError(.fileWriteFileExists) }
        }
        var (dir, file) = try location()
        try FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true,
                                                attributes: [.posixPermissions: 0o700])
        var values = URLResourceValues()
        values.isExcludedFromBackup = true
        try dir.setResourceValues(values)
        try JSONEncoder().encode(intent).write(to: file, options: [.atomic, .completeFileProtection])
        let handle = try FileHandle(forWritingTo: file)
        defer { try? handle.close() }
        try handle.synchronize()
        guard try pending() == intent else { throw CocoaError(.fileWriteUnknown) }
    }

    func remove(_ intent: PriorityRecoveryIntent) throws {
        guard let existing = try pending() else { return }
        guard existing == intent else { return }
        try FileManager.default.removeItem(at: location().1)
    }
}

@MainActor
struct PulseConnectionRecoveryJournal {
    let owner: String
    let gateway: URL

    private func digest(_ input:String)->String {
        SHA256.hash(data:Data(input.utf8)).map{String(format:"%02x",$0)}.joined()
    }
    private func directory() throws -> URL {
        let root=try FileManager.default.url(for:.applicationSupportDirectory,in:.userDomainMask,appropriateFor:nil,create:true)
        let scope="\(owner.utf8.count):\(owner)\(gateway.absoluteString)"
        return root.appendingPathComponent("connection-recovery-v1",isDirectory:true).appendingPathComponent(digest(scope),isDirectory:true)
    }
    private func location(_ peer:String) throws -> (URL,URL) {
        let dir=try directory()
        return (dir,dir.appendingPathComponent(digest(peer)+".json"))
    }
    func pending(peer:String?=nil,afterPeer:String?=nil) throws -> ConnectionRecoveryIntent? {
        if let peer{return try read(location(peer).1)}
        let dir=try directory()
        let files:[URL]
        do{files=try FileManager.default.contentsOfDirectory(at:dir,includingPropertiesForKeys:nil,options:[.skipsHiddenFiles])}
        catch let error as CocoaError where error.code == .fileReadNoSuchFile || error.code == .fileNoSuchFile{return nil}
        let after=afterPeer.map{digest($0)+".json"}
        let sorted=files.filter{$0.lastPathComponent != after}.sorted{
            let left=$0.lastPathComponent,right=$1.lastPathComponent
            if let after,(left<after) != (right<after){return left>=after}
            return left<right
        }
        for file in sorted where file.lastPathComponent.range(of:"^[a-f0-9]{64}[.]json$",options:.regularExpression) != nil {
            if let intent=try? read(file),file.lastPathComponent==digest(intent.peer)+".json"{return intent}
        }
        return nil
    }
    private func read(_ file:URL) throws -> ConnectionRecoveryIntent? {
        let handle: FileHandle
        do { handle = try FileHandle(forReadingFrom: file) }
        catch let error as CocoaError where error.code == .fileReadNoSuchFile || error.code == .fileNoSuchFile { return nil }
        defer { try? handle.close() }
        guard let bytes = try handle.read(upToCount: 1025), (1...1024).contains(bytes.count) else {
            throw CocoaError(.coderReadCorrupt)
        }
        let intent = try JSONDecoder().decode(ConnectionRecoveryIntent.self, from: bytes)
        guard intent.valid else { throw CocoaError(.coderReadCorrupt) }
        return intent
    }

    func record(_ intent: ConnectionRecoveryIntent) throws {
        guard intent.valid else { throw CocoaError(.coderInvalidValue) }
        let existing = try pending(peer:intent.peer)
        if existing == intent { return }
        if var existing {
            guard existing.cancelRequested != true, intent.cancelRequested == true else {
                throw CocoaError(.fileWriteFileExists)
            }
            existing.cancelRequested = true
            guard existing == intent else { throw CocoaError(.fileWriteFileExists) }
        }
        var (dir, file) = try location(intent.peer)
        try FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true,
                                                attributes: [.posixPermissions: 0o700])
        var values = URLResourceValues()
        values.isExcludedFromBackup = true
        try dir.setResourceValues(values)
        try JSONEncoder().encode(intent).write(to: file, options: [.atomic, .completeFileProtection])
        let handle = try FileHandle(forWritingTo: file)
        defer { try? handle.close() }
        try handle.synchronize()
        guard try pending(peer:intent.peer) == intent else { throw CocoaError(.fileWriteUnknown) }
    }

    func remove(_ intent: ConnectionRecoveryIntent) throws {
        guard let existing = try pending(peer:intent.peer) else { return }
        guard existing == intent else { return }
        try FileManager.default.removeItem(at: location(intent.peer).1)
    }
}

@MainActor
struct PulseProfileAudioPublicationJournal {
    let owner: String
    let gateway:URL
    let lane:String

    private func location() throws -> (URL, URL) {
        guard ["voice-bio","profile-soundtrack"].contains(lane) else{throw CocoaError(.coderInvalidValue)}
        let root = try FileManager.default.url(for: .applicationSupportDirectory, in: .userDomainMask,
                                              appropriateFor: nil, create: true)
        let dir = root.appendingPathComponent("profile-audio-recovery-v1", isDirectory: true)
        let scope = "\(owner.utf8.count):\(owner)\(gateway.absoluteString)"
        let name = SHA256.hash(data: Data(scope.utf8)).map { String(format: "%02x", $0) }.joined()
        return (dir, dir.appendingPathComponent(name+"-"+lane+".json"))
    }

    func pending() throws -> PendingProfileAudioSave? {
        let (_, file) = try location()
        let handle: FileHandle
        do { handle = try FileHandle(forReadingFrom: file) }
        catch let error as CocoaError where error.code == .fileReadNoSuchFile || error.code == .fileNoSuchFile { return nil }
        defer { try? handle.close() }
        guard let bytes = try handle.read(upToCount: 1025), (1...1024).contains(bytes.count) else {
            throw CocoaError(.coderReadCorrupt)
        }
        let intent = try JSONDecoder().decode(PendingProfileAudioSave.self, from: bytes)
        guard intent.valid else { throw CocoaError(.coderReadCorrupt) }
        return intent
    }

    func record(_ intent: PendingProfileAudioSave) throws {
        guard intent.valid else { throw CocoaError(.coderInvalidValue) }
        let existing = try pending()
        if existing == intent { return }
        guard existing==nil else{throw CocoaError(.fileWriteFileExists)}
        var (dir, file) = try location()
        try FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true,
                                                attributes: [.posixPermissions: 0o700])
        var values = URLResourceValues()
        values.isExcludedFromBackup = true
        try dir.setResourceValues(values)
        try JSONEncoder().encode(intent).write(to: file, options: [.atomic, .completeFileProtection])
        let handle = try FileHandle(forWritingTo: file)
        defer { try? handle.close() }
        try handle.synchronize()
        guard try pending() == intent else { throw CocoaError(.fileWriteUnknown) }
    }

    func remove(_ intent: PendingProfileAudioSave) throws {
        guard let existing = try pending() else { return }
        guard existing == intent else { return }
        try FileManager.default.removeItem(at: location().1)
    }
}
