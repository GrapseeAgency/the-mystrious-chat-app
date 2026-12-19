import SwiftUI
import UIKit

/// The multiline native composer, with public UITextView edit-menu lifecycle
/// callbacks. SwiftUI's TextField does not expose these callbacks; scene/focus
/// changes alone cannot detect a floating Copy/Paste menu.
/// Where the composer's caret last was, as a UTF-16 offset into its text. The emoji picker
/// inserts there; NSNotFound means the field has not reported a caret, so the end is used.
final class PulseComposerCaret {
    var offset: Int = NSNotFound
}

struct PulseComposerInput: UIViewRepresentable {
    @Binding var text: String
    /// Optional: kept up to date with the caret while the field is edited.
    var caret: PulseComposerCaret? = nil
    @Binding var focused: Bool
    let placeholder: String
    let accessibilityInputName: String
    let accessibilityID: String?
    let minimumTouchHeight: CGFloat
    let session: PulseSession
    var textColor: UIColor = .label
    var placeholderColor: UIColor = .placeholderText
    let font: UIFont?
    let darkSurface: Bool
    @Environment(\.pulseBotanicalTheme) private var theme
    @Environment(\.colorScheme) private var scheme
    @Environment(\.colorSchemeContrast) private var systemContrast
    @Environment(\.pulseRaisedContrast) private var raised
    @Environment(\.dynamicTypeSize) private var dynamicTypeSize
    @Environment(\.layoutDirection) private var layoutDirection
    @Environment(\.isEnabled) private var enabled

    init(text: Binding<String>, focused: Binding<Bool>, placeholder: String, session: PulseSession,
         textColor: UIColor = .label, placeholderColor: UIColor = .placeholderText,
         font: UIFont? = nil,
         accessibilityInputName: String = "Message", darkSurface: Bool = false, caret: PulseComposerCaret? = nil,
         accessibilityID: String? = nil, minimumTouchHeight: CGFloat = 0) {
        self.accessibilityID = accessibilityID
        self.minimumTouchHeight = minimumTouchHeight
        self.darkSurface = darkSurface
        self.caret = caret
        self._text = text; self._focused = focused
        self.placeholder = placeholder; self.session = session
        self.accessibilityInputName = accessibilityInputName
        self.textColor = textColor; self.placeholderColor = placeholderColor; self.font = font
    }

    private var resolvedFont: UIFont {
        let traits = UITraitCollection(preferredContentSizeCategory: dynamicTypeSize.pulseContentSizeCategory)
        if let font { return UIFontMetrics(forTextStyle: .body).scaledFont(for: font, compatibleWith: traits) }
        return UIFont.preferredFont(forTextStyle: .body, compatibleWith: traits)
    }

    func makeCoordinator() -> Coordinator { Coordinator(self) }

    func makeUIView(context: Context) -> PulseComposerTextView {
        let view = PulseComposerTextView(frame: .zero, textContainer: nil)
        view.delegate = context.coordinator
        view.backgroundColor = .clear
        view.textContainerInset = .zero
        view.textContainer.lineFragmentPadding = 0
        view.isAccessibilityElement = true
        view.isScrollEnabled = false
        // Resolve once from the effective SwiftUI environment, which already
        // includes the app floor and any larger size selected in iOS.
        view.adjustsFontForContentSizeCategory = false
        view.autocapitalizationType = .sentences
        view.setContentCompressionResistancePriority(.defaultLow, for: .horizontal)
        return view
    }

    func updateUIView(_ view: PulseComposerTextView, context: Context) {
        let coordinator = context.coordinator
        coordinator.parent = self
        coordinator.focusRevision &+= 1
        coordinator.updatingView = true
        defer { coordinator.updatingView = false }
        if view.text != text { view.text = text }
        if let caret { caret.offset = view.selectedRange.location }
        let font = resolvedFont
        if view.font != font {
            view.font = font
            view.invalidateIntrinsicContentSize()
        }
        // The visible composer pill gives its text editor a real UIKit hit area.
        // Padding on the SwiftUI wrapper alone leaves a 22pt AX TextView.
        let inset = Self.verticalInset(line: font.lineHeight, minimum: minimumTouchHeight)
        let editorInsets = UIEdgeInsets(top: inset, left: 0, bottom: inset, right: 0)
        if view.textContainerInset != editorInsets {
            view.textContainerInset = editorInsets
            view.invalidateIntrinsicContentSize()
        }
        // Keep a live draft, marked text and selection intact as the appearance changes.
        let insertionInk = PulseSeasonControl.nativeInk(.action, for: theme, dark: darkSurface || scheme == .dark,
                                                        raised: raised || systemContrast == .increased)
            ?? UIColor(PulseTheme.emberGlowTop)
        if view.tintColor != insertionInk { view.tintColor = insertionInk }
        if view.textColor != textColor { view.textColor = textColor }
        // An empty composer follows the app layout, even if the prompt
        // falls back to English. Actual draft text still uses natural BiDi.
        view.placeholder.textAlignment = layoutDirection == .rightToLeft ? .right : .left
        view.placeholder.text = placeholder
        view.placeholder.font = font
        view.placeholder.textColor = placeholderColor
        view.placeholder.isHidden = !text.isEmpty
        view.accessibilityLabel = accessibilityInputName
        view.accessibilityIdentifier = accessibilityID
        view.accessibilityUserInputLabels = [accessibilityInputName, "\(accessibilityInputName) field"]
        view.isEditable = enabled
        view.isSelectable = enabled
        view.desiredFocus = focused && enabled
        if view.desiredFocus && view.window != nil && !view.isFirstResponder { view.becomeFirstResponder() }
        if !view.desiredFocus && view.isFirstResponder { view.resignFirstResponder() }
        if !enabled && focused { coordinator.updateFocus(false) }
        view.setNeedsLayout()
    }

    func sizeThatFits(_ proposal: ProposedViewSize, uiView: PulseComposerTextView, context: Context) -> CGSize? {
        guard let width = proposal.width, width.isFinite, width > 0 else { return nil }
        let full = uiView.sizeThatFits(CGSize(width: width, height: .greatestFiniteMagnitude))
        let line = (uiView.font ?? resolvedFont).lineHeight
        let inset = Self.verticalInset(line: line, minimum: minimumTouchHeight)
        let measuredInsets = uiView.textContainerInset.top + uiView.textContainerInset.bottom
        let inside = Self.height(content: full.height - measuredInsets, line: line)
        let height = max(minimumTouchHeight, inside + 2 * inset)
        uiView.isScrollEnabled = full.height > height + 1
        return CGSize(width: width, height: height)
    }

    static func height(content: CGFloat, line: CGFloat) -> CGFloat { min(max(line, content), line * 5) }

    private static func verticalInset(line: CGFloat, minimum: CGFloat) -> CGFloat {
        max(0, (minimum - line) / 2)
    }

    static func dismantleUIView(_ view: PulseComposerTextView, coordinator: Coordinator) {
        coordinator.finishMenu(coordinator.menu.ticket)
        coordinator.finishWritingTools()
        view.delegate = nil
        view.resignFirstResponder()
    }

    final class Coordinator: NSObject, UITextViewDelegate {
        var parent: PulseComposerInput
        var updatingView = false
        var focusRevision: UInt64 = 0
        private(set) var menu = PulseMenuVisibility()
        private let menuID = UUID()
        private weak var menuSession: PulseSession?
        private let writingToolsID = UUID()
        private weak var writingToolsSession: PulseSession?
        private(set) var writingToolsActive = false
        init(_ parent: PulseComposerInput) { self.parent = parent }

        func textViewDidChange(_ textView: UITextView) {
            parent.text = textView.text
            if let caret = parent.caret { caret.offset = textView.selectedRange.location }
            (textView as? PulseComposerTextView)?.placeholder.isHidden = !textView.text.isEmpty
            textView.invalidateIntrinsicContentSize()
        }
        func textViewDidBeginEditing(_ textView: UITextView) { updateFocus(true) }
        func textViewDidEndEditing(_ textView: UITextView) { updateFocus(false) }
        func updateFocus(_ focused: Bool) {
            guard parent.focused != focused else { return }
            if updatingView {
                let binding = parent.$focused, revision = focusRevision
                DispatchQueue.main.async { [weak self] in
                    guard let self, self.focusRevision == revision else { return }
                    binding.wrappedValue = focused
                }
            } else { parent.focused = focused }
        }

        func textView(_ textView: UITextView, willPresentEditMenuWith animator: UIEditMenuInteractionAnimating) {
            if menuSession !== parent.session {
                menuSession?.setTransientReadObscured(menuID, false)
                menuSession = parent.session
            }
            menu.begin()
            menuSession?.setTransientReadObscured(menuID, true)
        }
        func textView(_ textView: UITextView, willDismissEditMenuWith animator: UIEditMenuInteractionAnimating) {
            let ticket = menu.ticket
            animator.addCompletion { [weak self] in self?.finishMenu(ticket) }
        }
        @available(iOS 18.0, *)
        func textViewWritingToolsWillBegin(_ textView: UITextView) {
            if writingToolsSession !== parent.session {
                writingToolsSession?.setTransientReadObscured(writingToolsID, false)
                writingToolsSession = parent.session
            }
            writingToolsActive = true
            writingToolsSession?.setTransientReadObscured(writingToolsID, true)
        }
        @available(iOS 18.0, *)
        func textViewWritingToolsDidEnd(_ textView: UITextView) {
            if parent.text != textView.text { textViewDidChange(textView) }
            finishWritingTools()
        }
        func finishWritingTools() {
            guard writingToolsActive else { return }
            writingToolsActive = false
            writingToolsSession?.setTransientReadObscured(writingToolsID, false)
        }

        func finishMenu(_ ticket: UUID?) {
            guard menu.end(ticket) else { return }
            menuSession?.setTransientReadObscured(menuID, false)
        }
    }
}

final class PulseComposerTextView: UITextView {
    let placeholder = UILabel()
    var desiredFocus = false


    override init(frame: CGRect, textContainer: NSTextContainer?) {
        super.init(frame: frame, textContainer: textContainer)
        placeholder.isUserInteractionEnabled = false
        placeholder.isAccessibilityElement = false
        addSubview(placeholder)
    }
    required init?(coder: NSCoder) { fatalError("Use init(frame:textContainer:)") }
    override func layoutSubviews() {
        super.layoutSubviews()
        let lineHeight = (font ?? .preferredFont(forTextStyle: .body)).lineHeight
        placeholder.frame = CGRect(x: textContainerInset.left, y: textContainerInset.top,
                                   width: bounds.width - textContainerInset.left - textContainerInset.right,
                                   height: lineHeight)
    }
    override func didMoveToWindow() {
        super.didMoveToWindow()
        if window != nil && desiredFocus && !isFirstResponder { becomeFirstResponder() }
    }
    override func accessibilityActivate() -> Bool {
        guard isEditable, isUserInteractionEnabled, window != nil else { return false }
        return isFirstResponder || becomeFirstResponder()
    }
    // Keep the plain-text behavior of the original TextField. Rich clipboard
    // attributes must not replace the autumn composer font/colors.
    override func paste(_ sender: Any?) {
        if let text = UIPasteboard.general.string ?? UIPasteboard.general.url?.absoluteString { insertText(text) }
    }
}

/// Reflows utility controls without replacing the UIKit editor or its first responder.
struct PulseAdaptiveComposerRow<Leading: View, Editor: View, Trailing: View>: View {
    @Environment(\.dynamicTypeSize) private var textSize
    private let leading: Leading
    private let editor: Editor
    private let trailing: Trailing

    init(@ViewBuilder leading: () -> Leading, @ViewBuilder editor: () -> Editor, @ViewBuilder trailing: () -> Trailing) {
        self.leading = leading()
        self.editor = editor()
        self.trailing = trailing()
    }

    var body: some View {
        PulseComposerRowLayout(minimumEditorWidth: textSize >= .xxxLarge ? 180 : 110) {
            ZStack(alignment: .leading) { leading }
            ZStack(alignment: .leading) { editor }
            ZStack(alignment: .trailing) { trailing }
        }
    }
}

private struct PulseComposerRowLayout: Layout {
    let minimumEditorWidth: CGFloat
    private let gap: CGFloat = 4

    private struct Parts {
        let start: CGSize
        let editor: CGSize
        let end: CGSize
        let below: Bool

        var railHeight: CGFloat { max(start.height, end.height) }
    }

    private func parts(width: CGFloat, subviews: Subviews) -> Parts {
        let actionProposal = ProposedViewSize(width: width / 2, height: nil)
        let start = subviews[0].sizeThatFits(actionProposal)
        let end = subviews[2].sizeThatFits(actionProposal)
        let inline = max(0, width - start.width - end.width - 2 * gap)
        let below = inline < minimumEditorWidth
        let editorWidth = below ? width : inline
        let editor = subviews[1].sizeThatFits(ProposedViewSize(width: editorWidth, height: nil))
        return Parts(start: start, editor: CGSize(width: editorWidth, height: editor.height), end: end, below: below)
    }

    func sizeThatFits(proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) -> CGSize {
        guard subviews.count == 3 else { return .zero }
        let width = proposal.width.flatMap { $0.isFinite ? $0 : nil } ?? 264
        guard width > 0 else { return .zero }
        let p = parts(width: width, subviews: subviews)
        return CGSize(width: width, height: p.below ? p.editor.height + gap + p.railHeight : max(p.editor.height, p.railHeight))
    }

    func placeSubviews(in bounds: CGRect, proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) {
        guard subviews.count == 3, bounds.width > 0 else { return }
        let p = parts(width: bounds.width, subviews: subviews)
        // SwiftUI mirrors the logical coordinates in right-to-left locales.
        func place(_ index: Int, size: CGSize, x: CGFloat, y: CGFloat) {
            subviews[index].place(at: CGPoint(x: bounds.minX + x, y: bounds.minY + y),
                                  anchor: .topLeading, proposal: ProposedViewSize(width: size.width, height: size.height))
        }
        place(0, size: p.start, x: 0, y: bounds.height - p.start.height)
        place(1, size: p.editor, x: p.below ? 0 : p.start.width + gap, y: p.below ? 0 : bounds.height - p.editor.height)
        place(2, size: p.end, x: max(0, bounds.width - p.end.width), y: bounds.height - p.end.height)
    }
}
