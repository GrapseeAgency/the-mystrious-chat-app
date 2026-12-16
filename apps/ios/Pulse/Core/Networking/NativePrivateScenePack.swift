import Foundation

private let maxPackRevision = 9_007_199_254_740_991

private func validPackOperation(_ value: String) -> Bool {
    value.utf8.count == 36 && value.range(of: "^[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}$",
                                        options: .regularExpression) != nil
}

private func validPackRecipeBytes(_ value: String) -> Bool {
    (1...1_536).contains(value.utf8.count) && value.utf8.allSatisfy { $0 == 10 || (32...126).contains($0) }
}

struct PrivateScenePackWrite {
    let operationId: String
    let expectedRevision: Int
    let recipe: String?

    var valid: Bool {
        validPackOperation(operationId) && (0..<maxPackRevision).contains(expectedRevision)
            && (recipe.map(validPackRecipeBytes) ?? true)
    }
}

struct PrivateScenePackReceipt: Decodable {
    struct Content: Decodable {
        let recipe: String
        let sha256: String
    }
    struct Operation: Decodable {
        let operationId: String
        let kind: String
        let reviewedRevision: Int
        let revision: Int
    }

    let version: Int
    let ownerId: String
    let revision: Int
    let available: Bool
    let hasPack: Bool
    let canSave: Bool
    let canDelete: Bool
    let pack: Content?
    let operation: Operation?

    func confirmed(owner: String) -> Bool {
        guard version == 1, ownerId == owner, (0...maxPackRevision).contains(revision),
              canDelete == hasPack, !canSave || available, (pack != nil) == (hasPack && canSave),
              !hasPack || revision > 0 else { return false }
        if let pack {
            guard validPackRecipeBytes(pack.recipe), pack.sha256.utf8.count == 64,
                  pack.sha256.utf8.allSatisfy({ (48...57).contains($0) || (97...102).contains($0) }) else { return false }
        }
        if let operation {
            guard revision > 0, operation.revision == revision, operation.reviewedRevision == revision - 1,
                  validPackOperation(operation.operationId), operation.kind == (hasPack ? "save" : "delete"),
                  canSave || operation.kind == "delete" else { return false }
        }
        return revision == 0 || operation != nil || (hasPack && !canSave)
    }

    func confirms(_ request: PrivateScenePackWrite) -> Bool {
        guard request.valid, let operation, operation.operationId == request.operationId,
              operation.reviewedRevision == request.expectedRevision, revision == request.expectedRevision + 1,
              operation.revision == revision else { return false }
        if let recipe = request.recipe {
            return operation.kind == "save" && hasPack && canSave && pack?.recipe == recipe
        }
        return operation.kind == "delete" && !hasPack && pack == nil
    }
}
