import SwiftUI

struct AnuxeveLegalLinks: View {
    let gateway: String?
    let checkoutPolicy: String?
    private let isCurrent: () -> Bool

    init(gateway: String?, checkoutPolicy: String? = nil, isCurrent: @escaping () -> Bool = { true }) {
        self.gateway = gateway
        self.checkoutPolicy = checkoutPolicy
        self.isCurrent = isCurrent
    }
    @Environment(\.openURL) private var openURL
    @State private var failed = false

    private var policyURL: URL? {
        guard let gateway,
              var components = URLComponents(string: gateway),
              components.scheme?.lowercased() == "https",
              let host = components.host, !host.isEmpty, host != "offline.pulse.unconfigured",
              components.user == nil, components.password == nil,
              components.percentEncodedQuery == nil, components.fragment == nil,
              components.percentEncodedPath == components.path,
              !components.path.split(separator: "/").contains(where: { $0 == "." || $0 == ".." })
        else { return nil }
        let root = String(components.path.reversed().drop(while: { $0 == "/" }).reversed())
        components.path = root + "/legal"
        if let checkoutPolicy {
            guard checkoutPolicy.utf8.count == 64,
                  checkoutPolicy.utf8.allSatisfy({ (48...57).contains($0) || (97...102).contains($0) })
            else { return nil }
            components.queryItems = [URLQueryItem(name: "checkout", value: checkoutPolicy)]
        }
        return components.url
    }

    var body: some View {
        if let policyURL {
            VStack(alignment: .leading, spacing: 4) {
                Button {
                    failed = false
                    guard isCurrent() else { failed = true; return }
                    openURL(policyURL) { accepted in failed = !accepted }
                } label: {
                    Label("Terms & Policies", systemImage: "arrow.up.right.square")
                }
                .buttonStyle(.borderless)
                if failed { Text("Couldn’t open Terms & Policies.").font(.caption).foregroundStyle(.secondary) }
            }
            .onChange(of: policyURL) { _, _ in failed = false }
        }
    }
}
