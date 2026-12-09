import Foundation

enum ProfilePostSection: String {
    case posts, replies, media

    fileprivate func admits(_ note: UpdateNote) -> Bool {
        switch self {
        case .posts: return note.kind != "reply"
        case .replies: return note.kind == "reply"
        case .media: return ["post","quote"].contains(note.kind) && !note.media.isEmpty
        }
    }
}

struct ProfilePostWindow: Equatable {
    let author: String
    let section: ProfilePostSection
    var before: String? = nil

    fileprivate static func sequence(_ value: String) -> Int64? {
        guard let n = Int64(value), n > 0, String(n) == value else { return nil }
        return n
    }
    func path() throws -> String {
        guard PulseAPIClient.validUpdateId(author), before.map({ Self.sequence($0) != nil }) != false else {
            throw ProfilePostReadError.unavailable
        }
        return "/api/v2/updates/authors/" + author + "/posts?kind=" + section.rawValue +
            (before.map { "&before=" + $0 } ?? "")
    }
}

enum ProfilePostReadError: Error { case unavailable }

// This surface deliberately does not expose Saved, graph membership or feed recommendations.
struct ProfilePostPage: Decodable {
    let authorId, kind: String
    let author: UpdateAuthor
    let items: [UpdateNote]
    let nextBefore: String?

    func checked(_ request: ProfilePostWindow) throws -> Self {
        let prior = request.before.flatMap(ProfilePostWindow.sequence) ?? Int64.max
        guard authorId == request.author, author.id == authorId, kind == request.section.rawValue,
              items.count <= 30, Set(items.map(\.id)).count == items.count,
              items.allSatisfy({ row in
                  row.author.id == authorId && row.allowedProjection && row.followedReply == nil && request.section.admits(row) &&
                      (row.kind == "reply" ? row.parentId.map({ $0 != row.id && PulseAPIClient.validUpdateId($0) }) == true : row.parentId == nil)
              }),
              nextBefore.map({ cursor in items.count == 30 && ProfilePostWindow.sequence(cursor).map({ $0 < prior }) == true }) != false else {
            throw ProfilePostReadError.unavailable
        }
        return self
    }
}
