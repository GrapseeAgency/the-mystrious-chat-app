import Foundation

/// A list tap carries a single explicit author in the presenting account.
struct StoryListVisit:Identifiable {
    let id=UUID()
    let author:String
    let epoch:UUID

    func acceptsInitialRoster(_ liveAuthors:Set<String>,epoch current:UUID)->Bool {
        !author.isEmpty && epoch==current && liveAuthors.contains(author)
    }
}
