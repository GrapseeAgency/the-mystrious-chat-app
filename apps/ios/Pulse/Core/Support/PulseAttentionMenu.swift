import SwiftUI
import UIKit

/// Keep the native menu and its dismissal animation, while exposing the
/// presentation lifetime SwiftUI.Menu does not publish to a reading surface.
struct PulseAttentionMenu: UIViewRepresentable {
    let symbol: String
    let title: String
    let enabled: Bool
    let makeMenu: () -> UIMenu
    let visibilityChanged: (Bool) -> Void
    let integrated: Bool
    let templateAsset: String?

    @Environment(\.pulseBotanicalTheme) private var theme
    @Environment(\.colorScheme) private var scheme
    @Environment(\.colorSchemeContrast) private var systemContrast
    @Environment(\.pulseRaisedContrast) private var raised

    init(symbol: String, title: String, enabled: Bool, makeMenu: @escaping () -> UIMenu,
         visibilityChanged: @escaping (Bool) -> Void, integrated: Bool = false, templateAsset: String? = nil) {
        self.symbol = symbol
        self.title = title
        self.enabled = enabled
        self.makeMenu = makeMenu
        self.visibilityChanged = visibilityChanged
        self.integrated = integrated
        self.templateAsset = templateAsset
    }

    func makeUIView(context: Context) -> PulseAttentionMenuButton {
        let button = PulseAttentionMenuButton(frame: .zero)
        button.showsMenuAsPrimaryAction = true
        return button
    }

    func updateUIView(_ button: PulseAttentionMenuButton, context: Context) {
        let dark = scheme == .dark
        let strong = raised || systemContrast == .increased
        if let ink = PulseSeasonControl.nativeInk(.action, for: theme, dark: dark, raised: strong) {
            let fill = PulseUiTheme.tokens(for: theme, dark: dark).panelBg
            button.tintColor = ink
            button.backgroundColor = UIColor(red: CGFloat(fill.red), green: CGFloat(fill.green),
                                             blue: CGFloat(fill.blue), alpha: 1)
            button.layer.borderColor = ink.withAlphaComponent(strong ? 1 : 0.46).cgColor
        } else {
            button.tintColor = dark ? .white : .label
            button.backgroundColor = dark ? UIColor.white.withAlphaComponent(0.08) : .secondarySystemBackground
            button.layer.borderColor = (dark ? UIColor.white : .black).withAlphaComponent(strong ? 0.8 : 0.18).cgColor
        }
        if integrated {
            if theme == .glass { button.tintColor = UIColor.white.withAlphaComponent(strong ? 1 : 0.78) }
            button.backgroundColor = .clear
            button.layer.borderWidth = 0
        } else {
            button.layer.borderWidth = strong ? 2 : 1
        }
        button.accessibilityLabel = title
        button.visibilityChanged = visibilityChanged
        let icon = templateAsset.flatMap { UIImage(named: $0)?.withRenderingMode(.alwaysTemplate) }
            ?? UIImage(systemName: symbol, withConfiguration: UIImage.SymbolConfiguration(pointSize: integrated ? 17 : 22, weight: .medium))
        button.setImage(icon, for: .normal)
        button.menu = makeMenu()
        button.isEnabled = enabled
        if !enabled { button.contextMenuInteraction?.dismissMenu() }
    }

    static func dismantleUIView(_ button: PulseAttentionMenuButton, coordinator: ()) {
        button.contextMenuInteraction?.dismissMenu()
        button.endVisibility()
    }
}

final class PulseAttentionMenuButton: UIButton {
    var visibilityChanged: ((Bool) -> Void)?
    private var visibility = PulseMenuVisibility()

    override func layoutSubviews() {
        super.layoutSubviews()
        layer.cornerRadius = min(bounds.width, bounds.height) / 2
    }

    override func contextMenuInteraction(_ interaction: UIContextMenuInteraction,
        willDisplayMenuFor configuration: UIContextMenuConfiguration, animator: UIContextMenuInteractionAnimating?) {
        super.contextMenuInteraction(interaction, willDisplayMenuFor: configuration, animator: animator)
        visibility.begin()
        visibilityChanged?(true)
    }

    override func contextMenuInteraction(_ interaction: UIContextMenuInteraction,
        willEndFor configuration: UIContextMenuConfiguration, animator: UIContextMenuInteractionAnimating?) {
        super.contextMenuInteraction(interaction, willEndFor: configuration, animator: animator)
        let ticket = visibility.ticket
        let finish: () -> Void = { [weak self] in
            guard let self, self.visibility.end(ticket) else { return }
            self.visibilityChanged?(false)
        }
        if let animator { animator.addCompletion(finish) } else { finish() }
    }

    func endVisibility() {
        if visibility.end(visibility.ticket) { visibilityChanged?(false) }
    }
}

struct PulseMenuVisibility {
    private(set) var ticket: UUID?
    mutating func begin() { ticket = UUID() }
    mutating func end(_ ended: UUID?) -> Bool {
        guard let ended, ticket == ended else { return false }
        ticket = nil
        return true
    }
}
