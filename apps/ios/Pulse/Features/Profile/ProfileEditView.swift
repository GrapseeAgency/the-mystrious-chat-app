import SwiftUI
import PhotosUI

// ─────────────────────────────────────────────────────────────
// Wave 6 - profile edit (F-CP-04 + F-CP-09, profile-tab.tsx /
// handle-editor.tsx / avatar-editor.tsx parity): name (32), bio (140,
// web placeholder), status glyph picker (the 11 fixed stored values) +
// status text (48), 8 avatar color swatches, @handle editor (350 ms
// debounced live check with the verbatim copy), avatar upload
// (square ≤512 JPEG q0.85 → /api/uploads → PATCH). Only confirmed,
// current-session responses update the viewer mirror.
// ─────────────────────────────────────────────────────────────

/// Pure @handle availability state - the verdict derivation is testable
/// (handle-validation + suggestion tests) with zero networking involved.
struct HandleCheckState: Equatable {
    var value = ""
    /// the handle the latest availability result belongs to (staleness guard)
    var checkedValue: String?
    var available: Bool?
    var suggestion: String?
    /// 409 username_taken from the PATCH save (the server carries a suggestion)
    var clashSuggestion: String?
    var checking = false

    enum Verdict: Equatable {
        case empty
        case invalid
        case checking
        case free(String, suggestion: String?)
        case current
        case taken(String, suggestion: String?)
        case clash(String, suggestion: String?)
    }

    /// Web handle-editor verdict order: empty → invalid → checking →
    /// free → current-handle → taken → 409-clash.
    func verdict(currentHandle: String) -> Verdict {
        let trimmed = value.trimmingCharacters(in: .whitespaces)
        if trimmed.isEmpty { return .empty }
        guard pulseValidHandle(trimmed) else { return .invalid }
        if clashSuggestion != nil { return .clash(trimmed, suggestion: clashSuggestion) }
        if checking || checkedValue != trimmed { return .checking }
        if trimmed == currentHandle { return .current }
        if available == true { return .free(trimmed, suggestion: suggestion) }
        if available == false { return .taken(trimmed, suggestion: suggestion) }
        return .checking
    }

    /// The verbatim availability line (web handle-editor.tsx:137-224).
    static func message(for verdict: Verdict) -> String {
        switch verdict {
        case .empty: return "Type a handle, or leave empty."
        case .invalid: return "3–20 characters: a-z, 0-9, underscore."
        case .checking: return "" // spinner row
        case .free(let handle, _): return "@\(handle) is free"
        case .current: return "That's your current handle"
        case .taken(let handle, _): return "@\(handle) is taken"
        case .clash(let handle, _): return "@\(handle) was just taken"
        }
    }
}

@MainActor
struct ProfileEditView: View {
    @ObservedObject var session: PulseSession
    @ObservedObject var prefs: PulsePrefs

    @Environment(\.dismiss) private var dismiss
    @Environment(\.dynamicTypeSize) private var editorTextSize
    @Environment(\.colorScheme) private var editorScheme

    // field limits - the exact server contract (users/[id] route.ts)
    static let nameMax = 32
    static let aboutMax = 140
    static let statusMax = 48
    /// R18-b - the 11 stored status IDS (web STATUS_ICON_IDS); each renders
    /// through its PulseStatusIconId SF Symbol, never as a raw emoji.
    static let statusGlyphs = PulseStatusIconId.allCases.map(\.rawValue)
    /// The 8 avatar colors (web PULSE_COLORS).
    static let colors = ["emerald", "rose", "amber", "violet", "teal", "orange", "pink", "cyan"]

    @State private var name = ""
    @State private var about = ""
    @State private var statusEmoji = ""
    @State private var statusText = ""
    @State private var color = "emerald"
    @State private var loaded = false
    @State private var loadingProfile = false
    @State private var profileLoadTask: Task<Void, Never>?
    @State private var profileLoadId = UUID()
    @State private var baselineForm = [String](repeating: "", count: 6)
    @State private var reviewedFields: [String: String] = [:]
    @State private var savedDraftFields: [String: String] = [:]
    @State private var editorDraftKey: String?
    @State private var reviewConflict = false
    @State private var editorOwner: ProfileMutationGate.Owner?
    @State private var mutationGate = ProfileMutationGate()
    @State private var operationTask: Task<Void, Never>?
    @State private var operationId = UUID()

    // avatar pipeline
    @State private var photoItem: PhotosPickerItem?
    @State private var avatarUploading = false
    @State private var avatarPreview: UIImage?
    @State private var removalReview:MediaRemovalReview?
    @State private var confirmingRemoval=false
    private struct MediaRemovalReview{
        let owner:ProfileMutationGate.Owner
        let cover:Bool
        let path:String
    }

    // Cover bytes retain a real 2:1 crop, rather than uploading a square avatar.
    @State private var coverItem: PhotosPickerItem?
    @State private var coverUploading = false

    // handle editor
    @State private var handleState = HandleCheckState()
    @State private var handleCheckTask: Task<Void, Never>?

    @State private var saving = false
    @State private var notice: String?

    // Section 13 item 8 - durable UNSAVED profile-edit intent (per account).
    @State private var profileDrafts = PulseProfileDraftJournal(defaults: .standard)

    private var viewer: PulseViewer? { prefs.viewer }
    private var soft: Bool { prefs.uiTheme == .glass }
    private var seasonal: Bool { !soft && prefs.uiTheme.seasonalAppearance != nil }
    private var formRowMaterial: Color? {
        if soft { return PulseSoftSurface.panel }
        return seasonal ? PulseTheme.readingSeasonField : nil
    }
    private var editorAccent: Color {
        if soft { return PulseSoftSurface.accent }
        return seasonal ? PulseTheme.readingSeasonAction : .primary
    }
    private var editorOnAccent: Color {
        if soft { return PulseSoftSurface.onAction }
        return seasonal ? PulseTheme.readingSeasonOnAction : (editorScheme == .dark ? .black : .white)
    }
    private var editorQuiet: Color { soft ? PulseSoftSurface.quiet : .secondary }
    private var editorFailure: Color { soft ? PulseSoftSurface.failure : (editorScheme == .dark ? Color(red: 1, green: 0.69, blue: 0.73) : Color(red: 0.55, green: 0.13, blue: 0.22)) }
    private var editorField: Color { soft ? PulseSoftSurface.control : PulseTheme.glassFill }
    private var editorSelection: Color { soft ? PulseSoftSurface.selected : editorAccent.opacity(0.13) }
    private var mediaLayout: AnyLayout {
        editorTextSize >= .xxLarge ? AnyLayout(VStackLayout(alignment: .leading, spacing: 6))
            : AnyLayout(HStackLayout(alignment: .center, spacing: 10))
    }

    var body: some View {
        NavigationStack {
            Form {
                if loaded {
                    identitySection
                        .listRowBackground(formRowMaterial)
                    statusSection
                        .listRowBackground(formRowMaterial)
                    colorSection
                        .listRowBackground(formRowMaterial)
                    if let owner = editorOwner, session.viewer?.id == owner.userId {
                        ProfileSceneWorkshop(session: session, subject: owner.userId,
                                             enabled: !saving && operationTask == nil && !reviewConflict &&
                                                !avatarUploading && !coverUploading)
                    }
                    handleSection
                        .listRowBackground(formRowMaterial)
                    if !savedDraftFields.isEmpty {
                        Section {
                            Text("Your current profile is shown above. Review it before applying the saved draft.")
                                .font(.footnote)
                            Button("Restore my draft", action: applySavedDraft)
                                .disabled(operationTask != nil || reviewConflict)
                        }
                        .listRowBackground(formRowMaterial)
                    }
                    saveSection
                } else {
                    Section {
                        if loadingProfile { ProgressView("Loading your profile…") }
                        if let notice { Text(notice).foregroundStyle(PulseTheme.amber600) }
                        if !loadingProfile { Button("Retry loading profile", action: seedFromViewer) }
                    }
                    .listRowBackground(formRowMaterial)
                }
            }
            .scrollContentBackground(soft || seasonal ? .hidden : .automatic)
            .seasonalSubpage(adaptiveInk: true)
            .tint(editorAccent)
            .navigationTitle("Edit profile")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Cancel") { discardDraft(); dismiss() }
                        .accessibilityLabel("Cancel profile editing")
                }
            }
            .onAppear(perform: seedFromViewer)
            .onDisappear {
                removalReview=nil;confirmingRemoval=false;stopOperations()
            }
            .alert("Remove this profile photo?",isPresented:$confirmingRemoval,presenting:removalReview){review in
                Button("Remove",role:.destructive){
                    removalReview=nil
                    guard currentOwner==review.owner,(review.cover ? viewer?.coverImage : viewer?.avatar)==review.path else{return}
                    launchOperation { await changeMedia(nil, cover:review.cover, removal:review) }
                }
                Button("Keep photo",role:.cancel){removalReview=nil}
            }message:{review in
                Text(review.cover ? "Your profile will show its standard cover instead." : "Your initials and avatar color will appear instead.")
            }
            .onChange(of: session.sessionGeneration) { _, _ in stopOperations(); dismiss() }
            .onChange(of: prefs.viewer?.id) { _, _ in stopOperations(); dismiss() }
            // Section 13 item 8 - every edit stages UNSAVED intent against
            // the owning account before any network round-trip.
            .onChange(of: name) { _, newValue in stageDraft(.name, value: newValue) }
            .onChange(of: about) { _, newValue in stageDraft(.about, value: newValue) }
            .onChange(of: photoItem) { _, item in
                guard let item else { return }
                photoItem = nil
                stageDraft(.photo, value: "picked") // picked-image marker BEFORE the confirmed save
                launchOperation { await uploadAvatar(item) }
            }
            .onChange(of: coverItem) { _, item in
                guard let item else { return }
                coverItem = nil
                launchOperation { await uploadCover(item) }
            }
        }
        // R17 Neo - sheets at 28pt (web sheet radius parity).
        .presentationCornerRadius(28)
    }

    // ── sections ─────────────────────────────────────────────

    private var identitySection: some View {
        Section("Identity") {
            VStack(alignment: .leading, spacing: 8) {
                HStack(spacing: 10) {
                    if let avatarPreview {
                        Image(uiImage: avatarPreview)
                            .resizable()
                            .scaledToFill()
                            .frame(width: 60, height: 60)
                            .clipShape(Circle())
                            .accessibilityHidden(true)
                    } else {
                        PulseAvatar(name: viewer?.name ?? "You", color: PulseTheme.color(named: color),
                                   photoPath: viewer?.avatar, size: 60, subject: viewer?.id)
                            .accessibilityHidden(true)
                    }
                    Text("Profile photo").font(.subheadline.weight(.semibold))
                }
                mediaLayout {
                    PhotosPicker(selection: $photoItem, matching: .images) {
                        mediaLabel(avatarUploading ? "Updating photo…" : "Change photo", busy: avatarUploading)
                    }
                    .buttonStyle(.borderless)
                    .tint(editorAccent)
                    .disabled(operationTask != nil)
                    if viewer?.avatar != nil {
                        Button(role: .destructive) { reviewRemoval(cover: false) } label: {
                            mediaLabel("Remove photo")
                        }
                        .buttonStyle(.borderless)
                        .tint(editorFailure)
                        .disabled(operationTask != nil)
                    }
                }
                Divider()
                mediaLayout {
                    PhotosPicker(selection: $coverItem, matching: .images) {
                        mediaLabel(coverUploading ? "Updating cover…" :
                            (viewer?.coverImage == nil ? "Add cover photo" : "Change cover"), busy: coverUploading)
                    }
                    .buttonStyle(.borderless)
                    .tint(editorAccent)
                    .disabled(operationTask != nil)
                    if viewer?.coverImage != nil {
                        Button(role: .destructive) { reviewRemoval(cover: true) } label: {
                            mediaLabel("Remove cover")
                        }
                        .buttonStyle(.borderless)
                        .tint(editorFailure)
                        .disabled(operationTask != nil)
                    }
                }
            }
            TextField("Display name", text: $name)
                .maxLength($name, max: Self.nameMax)
            TextField(
                "Bio",
                text: $about,
                prompt: Text("Hey there! I'm using Pulse."),
                axis: .vertical,
            )
            .maxLength($about, max: Self.aboutMax)
            .lineLimit(2...4)
        }
    }

    private func mediaLabel(_ title: String, busy: Bool = false) -> some View {
        HStack(spacing: 6) {
            if busy { ProgressView().controlSize(.small).accessibilityHidden(true) }
            Text(title).font(.subheadline.weight(.medium))
                .multilineTextAlignment(.leading)
                .fixedSize(horizontal: false, vertical: true)
        }
        .padding(.horizontal, 3)
        .frame(minWidth: 44, minHeight: 44, alignment: .leading)
        .contentShape(Rectangle())
    }

    private var statusSection: some View {
        Section("Status") {
            LazyVGrid(columns: [GridItem(.adaptive(minimum: 48), spacing: 7)], spacing: 7) {
                ForEach(Self.statusGlyphs, id: \.self) { glyph in
                    glyphButton(glyph)
                }
            }
            .padding(.vertical, 2)
            TextField(
                "Status text",
                text: $statusText,
                prompt: Text("What's happening? (optional)"),
            )
            .maxLength($statusText, max: Self.statusMax)
        }
    }

    private func glyphButton(_ glyph: String) -> some View {
        // R18-b - stored values are icon IDs; each renders through its
        // PulseStatusIconId SF Symbol, never as a raw emoji.
        let id = PulseStatusIconId.normalize(glyph) ?? PulseStatusIconId.fallback
        let selected = statusEmoji == glyph
        return Button {
            PulseHaptics.tap()
            statusEmoji = selected ? "" : glyph
        } label: {
            Image(systemName: id.symbolName)
                .font(.system(size: 17, weight: .semibold))
                .foregroundStyle(selected ? editorAccent : editorQuiet)
                .frame(width: 44, height: 44)
                .background(RoundedRectangle(cornerRadius: 12).fill(selected ? editorSelection : editorField))
                .overlay(
                    RoundedRectangle(cornerRadius: 12)
                        .strokeBorder(selected ? editorAccent : Color.clear, lineWidth: 2),
                )
        }
        .buttonStyle(PulseButtonStyle())
        .accessibilityLabel(id.label)
        .accessibilityAddTraits(selected ? .isSelected : [])
    }

    private var colorSection: some View {
        Section("Avatar color") {
            if let owner = editorOwner, loaded, currentOwner == owner {
                let savedName = baselineForm[0], savedColor = baselineForm[4]
                ProfileInitialsProof(savedName:savedName, savedColor:savedColor, draftName:name, draftColor:color,
                    available:{ proofCurrent(owner, savedName:savedName, savedColor:savedColor) },
                    restoreSavedColor:{
                        if proofCurrent(owner, savedName:savedName, savedColor:savedColor) { color = savedColor }
                    }).id(owner)
            }
            LazyVGrid(columns:[GridItem(.adaptive(minimum:48),spacing:10)],spacing:10) {
                ForEach(Self.colors, id: \.self) { candidate in
                    swatch(candidate)
                }
            }
            .padding(.vertical, 4)
        }
    }

    private func proofCurrent(_ owner: ProfileMutationGate.Owner, savedName: String, savedColor: String) -> Bool {
        loaded && currentOwner == owner && editorOwner == owner && mutationGate.owner == owner &&
            mutationGate.active == nil && !reviewConflict && !loadingProfile && !saving &&
            !avatarUploading && !coverUploading && !confirmingRemoval && operationTask == nil &&
            baselineForm[0] == savedName && baselineForm[4] == savedColor &&
            UIApplication.shared.applicationState == .active
    }

    private func swatch(_ candidate: String) -> some View {
        let selected = PulseTheme.profileAvatarColorName(color)==candidate
        let hex = PulseTheme.profileAvatarColors[candidate] ?? candidate
        return Button {
            if !selected { PulseHaptics.tap(); color = hex }
        } label: {
            Circle()
                .fill(PulseTheme.gradient(named: hex))
                .frame(width: 34, height: 34)
                .overlay(
                    Circle().strokeBorder(PulseTheme.accent, lineWidth: selected ? 2.5 : 0),
                )
                .overlay(alignment: .center) {
                    if selected {
                        Image(systemName: "checkmark")
                            .font(.system(size: 12, weight: .bold))
                            .foregroundStyle(.white)
                    }
                }
                .frame(minWidth:44,minHeight:44)
                .contentShape(Rectangle())
        }
        .buttonStyle(PulseButtonStyle())
        .accessibilityLabel("\(candidate.capitalized) avatar")
        .accessibilityAddTraits(selected ? .isSelected : [])
    }

    private var handleSection: some View {
        Section {
            HStack(spacing: 8) {
                Text("@")
                    .font(.system(size: 15, weight: .semibold))
                    .foregroundStyle(PulseTheme.textTertiary)
                TextField("e.g. alice_chen", text: handleBinding)
                    .textInputAutocapitalization(.never)
                    .autocorrectionDisabled()
            }
            handleVerdictLine
        } header: {
            Text("Your @handle")
        } footer: {
            Text("3–20 characters: lowercase letters, digits, underscore. Friends can find you by it.")
        }
    }

    private var handleBinding: Binding<String> {
        Binding(
            get: { handleState.value },
            set: { newValue in
                handleState.clashSuggestion = nil
                handleState.value = OnboardingViewModel.sanitizeHandle(newValue)
                stageDraft(.username, value: handleState.value)
                scheduleHandleCheck()
            },
        )
    }

    @ViewBuilder
    private var handleVerdictLine: some View {
        let verdict = handleState.verdict(currentHandle: viewer?.username ?? "")
        switch verdict {
        case .checking:
            HStack(spacing: 6) {
                ProgressView().controlSize(.small)
                Text("Checking @\(handleState.value.trimmingCharacters(in: .whitespaces))…")
                    .font(.footnote)
                    .foregroundStyle(PulseTheme.textSecondary)
            }
        case .free, .current:
            Label(HandleCheckState.message(for: verdict), systemImage: "checkmark")
                .font(.footnote.weight(.medium))
                .foregroundStyle(editorAccent)
        case .empty, .invalid:
            Text(HandleCheckState.message(for: verdict))
                .font(.footnote)
                .foregroundStyle(PulseTheme.textSecondary)
        case .taken(let handle, let suggestion), .clash(let handle, let suggestion):
            VStack(alignment: .leading, spacing: 6) {
                Label(HandleCheckState.message(for: verdict), systemImage: "xmark")
                    .font(.footnote.weight(.medium))
                    .foregroundStyle(editorFailure)
                if let suggestion, !suggestion.isEmpty {
                    Button {
                        PulseHaptics.tap()
                        handleState.clashSuggestion = nil
                        handleState.value = OnboardingViewModel.sanitizeHandle(suggestion)
                        scheduleHandleCheck()
                    } label: {
                        Text("Use @\(suggestion)")
                            .font(.caption.weight(.bold))
                            .padding(.horizontal, 10)
                            .frame(minWidth: 44, minHeight: 44)
                            .background(editorField, in: RoundedRectangle(cornerRadius: 12))
                            .contentShape(Rectangle())
                    }
                    .buttonStyle(.borderless)
                    .tint(editorAccent)
                }
            }
        }
    }

    private var saveSection: some View {
        Section {
            let ready = canSave && operationTask == nil
            Button {
                launchOperation { await save() }
            } label: {
                HStack(spacing: 7) {
                    if saving { ProgressView().controlSize(.small).tint(editorQuiet).accessibilityHidden(true) }
                    else { Image(systemName: "checkmark").accessibilityHidden(true) }
                    Text(saving ? "Saving changes…" : "Save changes").font(.subheadline.weight(.semibold))
                }
                .foregroundStyle(ready ? editorOnAccent : editorQuiet)
                .padding(.horizontal, 10)
                .frame(maxWidth: .infinity, minHeight: 48)
                .background(ready ? editorAccent : editorField, in: RoundedRectangle(cornerRadius: 13))
                .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .listRowBackground(formRowMaterial)
            .disabled(!ready)
            if let notice {
                Text(notice)
                    .font(.footnote)
                    .foregroundStyle(editorFailure)
            }
            if reviewConflict {
                Button("Review current profile", action: reviewCurrentProfile)
                    .disabled(operationTask != nil)
            }
        } footer: {
            Text("Confirmed changes appear in your profile, chats and mentions.")
        }
    }

    // ── derived ──────────────────────────────────────────────

    private var nameDirty: Bool {
        name.trimmingCharacters(in: .whitespaces) != baselineForm[0].trimmingCharacters(in: .whitespaces)
    }
    private var aboutDirty: Bool {
        about.trimmingCharacters(in: .whitespaces) != baselineForm[1].trimmingCharacters(in: .whitespaces)
    }
    private var statusIconDirty: Bool { statusEmoji != baselineForm[2] }
    private var statusTextDirty: Bool {
        statusText.trimmingCharacters(in: .whitespacesAndNewlines) !=
            baselineForm[3].trimmingCharacters(in: .whitespacesAndNewlines)
    }
    private var colorDirty: Bool { color != baselineForm[4] }
    private var handleDirty: Bool {
        handleState.value.trimmingCharacters(in: .whitespaces) != baselineForm[5].trimmingCharacters(in: .whitespaces)
    }

    private var canSave: Bool {
        let trimmedName = name.trimmingCharacters(in: .whitespaces)
        guard !reviewConflict, !trimmedName.isEmpty, trimmedName.utf16.count <= Self.nameMax else { return false }
        if handleDirty {
            let handle = handleState.value.trimmingCharacters(in: .whitespaces)
            if !pulseValidHandle(handle) { return false }
        }
        return nameDirty || aboutDirty || statusIconDirty || statusTextDirty || colorDirty || handleDirty
    }

    // ── actions ──────────────────────────────────────────────

    private var currentOwner: ProfileMutationGate.Owner? {
        guard let id = prefs.viewer?.id, session.viewer?.id == id,
              PulseWalletOperations.gatewayKey(session.api.baseURL) == PulseWalletOperations.gatewayKey(PulseEndpoints.gatewayURL) else { return nil }
        return .init(userId: id, session: session.sessionGeneration)
    }

    private func seedFromViewer() {
        guard let owner = currentOwner, let viewer else { return }
        if editorOwner == nil { editorOwner = owner }
        guard editorOwner == owner else { stopOperations(); dismiss(); return }
        mutationGate.bind(owner)
        guard !loaded, profileLoadTask == nil else { return }
        let api = session.api, store = session.store
        let gateway = PulseWalletOperations.gatewayKey(api.baseURL)
        editorDraftKey = "\(gateway.utf8.count):\(gateway)\(owner.userId)"
        let id = UUID(); profileLoadId = id
        let oldExtras = [prefs.viewerAbout, prefs.viewerStatusEmoji, prefs.viewerStatusText]
        loadingProfile = true; notice = nil
        profileLoadTask = Task { @MainActor in
            defer { if profileLoadId == id { profileLoadTask = nil; loadingProfile = false } }
            do {
                let basis = try await api.confirmedProfile(owner.userId)
                let user = basis.user
                guard !Task.isCancelled, profileLoadId == id, currentOwner == owner, mutationGate.owner == owner,
                      session.ownsSignedRoomRead(api, generation: owner.session, store: store) else { return }
                guard user.id == owner.userId, basis.hasSignedScope else {
                    throw PulseAPIClient.Failure(kind: .server, message: "Profile response did not match this account.")
                }
                adopt(user)
                baselineForm = formSnapshot
                reviewedFields = user.profileEditFields
                reviewConflict = false
                loaded = true
                offerSavedDraft()
                // Do not roll a locally updated mirror backward when a read was
                // already in flight. The editor's own baseline stays immutable.
                if prefs.viewer == viewer { prefs.setViewer(PulseViewer(from: user)) }
                if [prefs.viewerAbout, prefs.viewerStatusEmoji, prefs.viewerStatusText] == oldExtras {
                    prefs.setViewerProfile(about: user.about ?? "", statusEmoji: user.statusEmoji ?? "", statusText: user.statusText ?? "")
                }
            } catch {
                guard !Task.isCancelled, profileLoadId == id, currentOwner == owner, mutationGate.owner == owner else { return }
                notice = ChatsViewModel.describe(error)
            }
        }
    }

    private func launchOperation(_ work: @escaping @MainActor () async -> Void) {
        guard loaded, !reviewConflict, operationTask == nil, currentOwner == editorOwner, mutationGate.owner != nil else { return }
        let id = UUID(); operationId = id
        operationTask = Task { @MainActor in
            await work()
            if operationId == id { operationTask = nil }
        }
    }
    private func stopOperations() {
        operationId = UUID()
        profileLoadId = UUID(); profileLoadTask?.cancel(); profileLoadTask = nil; loadingProfile = false
        operationTask?.cancel(); operationTask = nil
        handleCheckTask?.cancel(); handleCheckTask = nil
        mutationGate.invalidate()
        avatarUploading = false; coverUploading = false; saving = false
    }

    // ── Section 13 item 8 - durable draft staging ──────────

    /// formSnapshot slot per draft field (nil = no baseline: the photo draft
    /// has no server-side counterpart in the form).
    private static let baselineSlots: [PulseProfileDraftJournal.Field: Int] = [
        .name: 0, .about: 1, .username: 5]

    private func stageDraft(_ field: PulseProfileDraftJournal.Field, value: String) {
        // Section 13 item 8 - only USER intent is draft material. SwiftUI
        // delivers onChange for PROGRAMMATIC writes too, so seeding server
        // truth on load and the post-save adopt() would otherwise persist
        // confirmed values as "unsaved" - and an edit brought back to the
        // baseline is no longer intent at all: its draft row retires.
        guard loaded, currentOwner == editorOwner, let owner = editorDraftKey else { return }
        if let slot = Self.baselineSlots[field], baselineForm[slot] == value {
            if savedDraftFields[field.rawValue] == nil { profileDrafts.clear(owner: owner, fields: [field]) }
        } else {
            savedDraftFields.removeValue(forKey: field.rawValue)
            profileDrafts.stage(owner: owner, field: field, value: value, retainEmpty: field == .about)
        }
    }

    /// A durable draft is a proposal, not permission to overwrite fields
    /// changed elsewhere while this editor was closed.
    private func offerSavedDraft() {
        guard currentOwner == editorOwner, let key = editorDraftKey else { return }
        let draft = profileDrafts.draft(owner: key)
        if savedDraftFields.isEmpty {
            savedDraftFields = ["name": draft.name, "about": draft.about, "username": draft.username].compactMapValues { $0 }
        }
        if draft.photo != nil, avatarPreview == nil {
            notice = "A profile photo was chosen but not saved. Pick it again to retry."
        }
    }

    private func applySavedDraft() {
        guard loaded, !reviewConflict, currentOwner == editorOwner else { return }
        let draft = savedDraftFields
        savedDraftFields = [:]
        if let name = draft["name"] { self.name = name }
        if let about = draft["about"] { self.about = about }
        if let icon = draft["statusEmoji"] { statusEmoji = icon }
        if let text = draft["statusText"] { statusText = text }
        if let color = draft["color"] { self.color = color }
        if let username = draft["username"] {
            handleState.value = username
            scheduleHandleCheck()
        }
    }

    private func reviewCurrentProfile() {
        guard reviewConflict, loaded, operationTask == nil, currentOwner == editorOwner else { return }
        let keys = ["name", "about", "statusEmoji", "statusText", "color", "username"]
        let values = formSnapshot
        for index in keys.indices where values[index] != baselineForm[index] {
            savedDraftFields[keys[index]] = values[index]
        }
        loaded = false
        seedFromViewer()
    }

    /// Confirmed fields leave the draft; an unrelated still-unsaved field
    /// survives. Only tickets owned by THIS editor can clear anything.
    private func clearDraft(_ fields: Set<PulseProfileDraftJournal.Field>, owner: ProfileMutationGate.Owner) {
        guard editorOwner == owner, currentOwner == owner, let key = editorDraftKey else { return }
        profileDrafts.clear(owner: key, fields: fields)
    }

    /// Explicit discard (the editor's Cancel) - the whole draft for THIS
    /// account retires; another account's draft is never touched.
    private func discardDraft() {
        guard currentOwner == editorOwner, let key = editorDraftKey else { return }
        savedDraftFields = [:]
        profileDrafts.clear(owner: key, fields: Set(PulseProfileDraftJournal.Field.allCases))
    }
    private func accepts(_ ticket: ProfileMutationGate.Ticket) -> Bool {
        !Task.isCancelled && mutationGate.accepts(ticket, current: currentOwner)
    }

    /// 350 ms debounced live availability - skipped while re-typing the
    /// current handle (web HANDLE_DEBOUNCE_MS parity).
    private func scheduleHandleCheck() {
        handleCheckTask?.cancel()
        let candidate = handleState.value.trimmingCharacters(in: .whitespaces)
        guard !candidate.isEmpty, pulseValidHandle(candidate) else {
            handleState.checking = false
            return
        }
        handleState.checking = true
        let prefs = self.prefs
        let session = self.session
        let owner = currentOwner
        let api = session.api
        handleCheckTask = Task { @MainActor in
            try? await Task.sleep(nanoseconds: 350_000_000)
            guard !Task.isCancelled, currentOwner == owner, mutationGate.owner == owner else { return }
            if candidate == (prefs.viewer?.username ?? "") {
                handleState.checking = false
                handleState.checkedValue = candidate
                handleState.available = true
                return
            }
            do {
                let result = try await api.checkUsername(candidate)
                guard !Task.isCancelled, currentOwner == owner, mutationGate.owner == owner,
                      handleState.value.trimmingCharacters(in: .whitespaces) == candidate else { return }
                handleState.checkedValue = candidate
                handleState.available = result.available
                handleState.suggestion = result.suggestion
            } catch {
                guard !Task.isCancelled, currentOwner == owner, mutationGate.owner == owner,
                      handleState.value.trimmingCharacters(in: .whitespaces) == candidate else { return }
                handleState.checkedValue = candidate
                handleState.available = nil
            }
            handleState.checking = false
        }
    }

    private func reviewRemoval(cover:Bool){
        guard let owner=currentOwner,let path=cover ? viewer?.coverImage : viewer?.avatar,!path.isEmpty else{return}
        removalReview=MediaRemovalReview(owner:owner,cover:cover,path:path)
        confirmingRemoval=true
    }
    private func uploadAvatar(_ item: PhotosPickerItem) async { await changeMedia(item, cover: false) }
    private func uploadCover(_ item: PhotosPickerItem) async { await changeMedia(item, cover: true) }

    /// Acquire ownership before the first suspension (including the picker
    /// transfer), and never re-read session.api halfway through the operation.
    private func changeMedia(_ item: PhotosPickerItem?, cover: Bool, removal:MediaRemovalReview?=nil) async {
        let field = cover ? "coverImage" : "avatar"
        guard let reviewedPath = reviewedFields[field] else { return }
        if item==nil{
            guard let removal,removal.cover==cover,currentOwner==removal.owner,
                  (cover ? viewer?.coverImage : viewer?.avatar)==removal.path, reviewedPath == removal.path else{return}
        }
        guard let ticket = mutationGate.begin(current: currentOwner) else { return }
        let api = session.api, store = session.store, epoch = session.sessionGeneration
        if cover { coverUploading = true } else { avatarUploading = true }
        defer {
            if mutationGate.active == ticket {
                mutationGate.finish(ticket)
                if cover { coverUploading = false } else { avatarUploading = false }
            }
        }
        do {
            var path = ""
            if let item {
                guard let photo = try await item.loadTransferable(type: PulsePickedPhoto.self) else {
                    throw CocoaError(.fileReadCorruptFile)
                }
                guard accepts(ticket), session.ownsSignedRoomRead(api, generation: epoch, store: store) else { return }
                guard let jpeg = cover ? PulseCoverImage.jpegData(from: photo.jpeg) : PulseAvatarImage.jpegData(from: photo.jpeg) else {
                    throw CocoaError(.fileReadCorruptFile)
                }
                let receipt = try await api.uploadMedia(dataUrl: PulseAvatarImage.dataUrl(jpeg),
                    clientKey: UUID().uuidString, requireReceipt: true)
                path = try PulseAvatarImage.managedPath(receipt)
                guard accepts(ticket) else { return }
                guard !path.isEmpty else { throw CocoaError(.fileReadCorruptFile) }
                // Section 13 item 8 - the upload identifier is staged BEFORE
                // the confirming PATCH so a lost reply keeps the intent.
                if !cover { stageDraft(.photo, value: path) }
            }
            guard accepts(ticket), session.ownsSignedRoomRead(api, generation: epoch, store: store) else { return }
            let receipt = try await api.updateProfileDurable(userId: ticket.owner.userId, body: [field: path],
                reviewed: [field: reviewedPath],
                current: { accepts(ticket) && session.ownsSignedRoomRead(api, generation: epoch, store: store) })
            let user = receipt.user
            guard accepts(ticket), session.ownsSignedRoomRead(api, generation: epoch, store: store),
                  let current = prefs.viewer else { return }
            if let current = prefs.profileRevision, let revision = receipt.revision, revision < current { return }
            guard user.id == ticket.owner.userId else {
                throw PulseAPIClient.Failure(kind: .server, message: "Profile response did not match this account. Refresh before retrying.")
            }
            let returnedPath=cover ? user.coverImage : user.avatar
            let exact:Bool
            if path.isEmpty{exact=returnedPath?.isEmpty ?? true}
            else if let returnedPath{exact=(try? PulseAvatarImage.managedPath(returnedPath))==path}
            else{exact=false}
            guard exact else{
                throw PulseAPIClient.Failure(kind:.server,message:"Couldn’t confirm the photo change. Refresh before retrying.")
            }
            // Media acknowledgement must not adopt the whole returned profile:
            // that would erase text currently being edited or unrelated fields.
            prefs.setViewer(PulseViewer(id: current.id, name: current.name, username: current.username,
                color: current.color, avatar: cover ? current.avatar : user.avatar,
                coverImage: cover ? user.coverImage : current.coverImage))
            prefs.noteProfileRevision(receipt.revision)
            reviewedFields[field] = user.profileEditFields[field]
            avatarPreview = nil
            notice = nil
            clearDraft([.photo], owner: ticket.owner) // the media save is CONFIRMED
            PulseHaptics.success()
            session.toasts.show(cover
                ? (item==nil ? "Cover photo removed" : "Cover photo updated")
                : (item==nil ? "Profile photo removed" : "Profile photo updated"))
        } catch {
            guard accepts(ticket) else { return }
            if (error as? PulseAPIClient.Failure)?.code == "profile_review_changed" { reviewConflict = true }
            notice = ChatsViewModel.describe(error)
        }
    }

    private var formSnapshot: [String] { [name, about, statusEmoji, statusText, color, handleState.value] }

    /// Apply confirmed fields only. A late failure cannot roll preferences back
    /// to an earlier account/profile, and edits made while saving stay editable.
    private func save() async {
        guard canSave, let ticket = mutationGate.begin(current: currentOwner) else { return }
        let api = session.api
        let submitted = formSnapshot
        saving = true; notice = nil
        defer { if mutationGate.active == ticket { mutationGate.finish(ticket); saving = false } }
        var body: [String: Any] = [:]
        if nameDirty { body["name"] = name.trimmingCharacters(in: .whitespaces) }
        if aboutDirty { body["about"] = about.trimmingCharacters(in: .whitespaces) }
        // The icon and text are separate fields. Don't overwrite the other
        // field with this editor's old snapshot when another device edits it.
        if statusIconDirty { body["statusEmoji"] = statusEmoji }
        if statusTextDirty { body["statusText"] = statusText.trimmingCharacters(in: .whitespacesAndNewlines) }
        if colorDirty { body["color"] = color }
        let handle = handleState.value.trimmingCharacters(in: .whitespaces)
        if handleDirty { body["username"] = handle }
        do {
            let store = session.store, epoch = session.sessionGeneration
            let reviewed = reviewedFields.filter { body[$0.key] != nil }
            let receipt = try await api.updateProfileDurable(userId: ticket.owner.userId, body: body,
                reviewed: reviewed,
                current: { accepts(ticket) && session.ownsSignedRoomRead(api, generation: epoch, store: store) })
            let user = receipt.user
            guard accepts(ticket), session.ownsSignedRoomRead(api, generation: epoch, store: store),
                  let current = prefs.viewer else { return }
            if let current = prefs.profileRevision, let revision = receipt.revision, revision < current { return }
            guard user.id == ticket.owner.userId else {
                throw PulseAPIClient.Failure(kind: .server, message: "Profile response did not match this account. Refresh before retrying.")
            }
            prefs.noteProfileRevision(receipt.revision)
            prefs.setViewer(PulseViewer(id: current.id,
                name: body["name"] == nil ? current.name : user.name,
                username: body["username"] == nil ? current.username : user.username,
                color: body["color"] == nil ? current.color : user.color,
                avatar: current.avatar, coverImage: current.coverImage))
            prefs.setViewerProfile(
                about: body["about"] == nil ? prefs.viewerAbout : user.about ?? "",
                statusEmoji: body["statusEmoji"] == nil ? prefs.viewerStatusEmoji : user.statusEmoji ?? "",
                statusText: body["statusText"] == nil ? prefs.viewerStatusText : user.statusText ?? "")
            let confirmed = [user.name, user.about ?? "", user.statusEmoji ?? "", user.statusText ?? "", user.color ?? "emerald", user.username ?? ""]
            let keys = ["name", "about", "statusEmoji", "statusText", "color", "username"]
            for index in keys.indices where body[keys[index]] != nil {
                baselineForm[index] = confirmed[index]
                reviewedFields[keys[index]] = user.profileEditFields[keys[index]]
            }
            // Section 13 item 8 - exactly the CONFIRMED fields re-sync through
            // stageDraft: a field whose value was brought back to the (now
            // confirmed) baseline retires its draft row, while a NEWER edit
            // typed while the request was in flight stays durably staged
            // (onChange never fires for it - no change happened since).
            PulseHaptics.success()
            if formSnapshot == submitted {
                adopt(user) // canonical server values land in the form first
                session.toasts.show("Profile updated")
                dismiss()
            } else {
                notice = "Submitted changes saved. Your newer edits are still here."
            }
            // The re-sync runs AFTER adopt so a field compares against the
            // canonical confirmed value, not the pre-save input echo.
            if body["name"] != nil { stageDraft(.name, value: name) }
            if body["about"] != nil { stageDraft(.about, value: about) }
            if body["username"] != nil { stageDraft(.username, value: handleState.value) }
        } catch let failure as PulseAPIClient.Failure where failure.status == 409 {
            guard accepts(ticket) else { return }
            if failure.code == "profile_review_changed" {
                reviewConflict = true
                notice = failure.message ?? "Review the current profile before saving."
            } else {
                if body["username"] != nil, handleState.value == submitted[5] { handleState.clashSuggestion = failure.suggestion }
                notice = failure.message ?? "Your profile change was not accepted."
            }
        } catch {
            guard accepts(ticket) else { return }
            notice = ChatsViewModel.describe(error)
        }
    }

    private func adopt(_ user: WireUser) {
        name = user.name
        about = user.about ?? ""
        statusEmoji = user.statusEmoji ?? ""
        statusText = user.statusText ?? ""
        color = user.color ?? "emerald"
        handleState.value = user.username ?? ""
        handleState.checkedValue = user.username
        handleState.available = true
        handleState.clashSuggestion = nil
    }
}

// ── tiny modifiers/helpers ────────────────────────────────────

private extension TextField {
    /// Hard cap while typing (web maxLength parity, no local state echo).
    func maxLength(_ binding: Binding<String>, max: Int) -> some View {
        self.onChange(of: binding.wrappedValue) { _, newValue in
            let clipped = ProfileTextLimit.clip(newValue, maximum: max)
            if clipped != newValue { binding.wrappedValue = clipped }
        }
    }
}
