# Anuxeve Unicode artwork

The catalog pins the supplied Unicode 18 roster of 3,972 sequences. 3,950 of them ship Apple's own emoji artwork, exported from the Apple Color Emoji font (macOS 26 build) with `scripts/render-apple-emoji.py`. The 22 newest Unicode entries have no Apple glyph and keep their restyled drawing. No emoji is drawn by a system font and no entry falls back to a generic smile.

## Licensing

The name and keyword index in `src/components/emoji/names.json` is derived from the Unicode CLDR project (https://cldr.unicode.org) and is used under the Unicode License, copyright Unicode, Inc.

Apple's emoji artwork is copyright Apple and licensed only for use on Apple's platforms. Shipping it in Pulse on other platforms is unlicensed use. This was a deliberate product decision by the project owner, taken after the risk was explained. Nothing under `assets/raw-png/` or `assets/raw-svg/` is committed, because this repository is public: the font lives outside the repo and is passed to the export script by path, and a fresh clone regenerates both folders with the commands below before `bun run emoji:assemble`. `assets/apple-emoji.json` records the font hash and every exported id, so the Apple artwork can be found and replaced quickly if that decision changes.

## Restyled fallback

To re-export after a roster or font change:

    python3 -m venv .venv-emoji && .venv-emoji/bin/pip install uharfbuzz fonttools pillow
    gh release download macos-26-20260722-484daf4e -R samuelngs/apple-emoji-ttf -p "AppleColorEmoji-Windows.ttf"
    .venv-emoji/bin/python scripts/render-apple-emoji.py --font AppleColorEmoji-Windows.ttf
    bun run emoji:assemble && bun run emoji:reaction-motion

`--audit` reports coverage without writing. The Windows build of the font is the one to use: it resolves 3,950 roster entries, where the Linux build stops at 3,554 because it lacks the two-skin-tone pairs. Images export at the font's largest strike, 96 px, and are upscaled to the 128 px masters.

Apple draws 154 roster pairs identically (shared flag designs, a person already facing right and its "facing right" variant, the family silhouettes). The assembler allows identical artwork only when both ids are listed in `assets/apple-emoji.json`; identical pixels from any other source still fail the build.

The 22 entries without an Apple glyph keep a restyled open-source drawing, resolved per entry, highest priority first:

1. Microsoft Fluent (MIT).
2. Twemoji 17 (CC-BY 4.0).
3. OpenMoji (CC-BY-SA 4.0).

## Commands

- `bun run emoji:restyle` fetches the base packs into a temp directory (needs network and `git`) and writes `assets/raw-svg/<id>.svg` for all 3,972. `--sources <dir>` reuses a previous download; `--audit` lists pink and red stops left on faces.
- `bun run emoji:manifest` regenerates the source catalog from `assets/unicode-18-emoji.txt`.
- `bun run emoji:assemble --preflight` checks complete source coverage and reports missing counts per category. It exits nonzero while compositions are missing.
- `bun run emoji:assemble --available` builds local review assets for the available artwork. Sharp rasterises each drawing, trims it to its ink, centres it on a 128 px master. The silhouette rim is switched off (`rimWidth`), because Apple's emoji carry no outline; set it to 2 to bring the rim back.. It derives 128 px WebPs and packs 64 px cells into 2048 px WebP atlases. It checks transparency, rejects identical masters and reports every duplicate at once before updating the output directories and runtime manifest.
- `bun run emoji:names <CLDR dir>` builds the search index `src/components/emoji/names.json` from Unicode CLDR's English names and keywords. It is committed, so this is only needed to refresh it.
- `bun run emoji:reaction-motion` generates and verifies the seven raster reaction animations using artwork listed in the generated vector catalog.
- `bun run emoji:encode` encodes additional numbered RGBA frame sequences, and stages Lottie JSON and Rive inputs. Motion verification checks transparent and opaque pixels in every decoded frame. WebM is withheld when FFmpeg decoding loses alpha.

The default full assembler exits before writing public files if coverage is incomplete. The picker loads only the versioned runtime catalog and sprite map. Drafts, wire messages and copy operations keep their Unicode text. The custom message renderer uses an unavailable-art indicator for unsupported emoji rather than a system emoji glyph.

## Artwork inputs

- `assets/raw-png/<id>.png` is written by the Apple export script and overrides the restyled drawing for that id.
- `scripts/restyle-svg-pack.ts` holds the palette: Fluent's face gold, its pink edge light turned amber, magenta mouths and hearts turned crimson, and plum linework turned brown. On yellow faces a full white eyeball with a pupil becomes one plain brown oval, as on Apple's faces; brows and mouth lines are thinned. An entry with no upstream drawing is an error, not a fallback.
- The assembler accepts self-contained vector geometry from `assets/raw-svg/` and rejects fonts, embedded raster content and external references. Preflight is a coverage and geometry check. Visual conformity and artwork licensing require review before adding a drop-in.
- Raster motion sequences use `assets/renders/<id>/frame_0001.png` onwards. Lottie and Rive masters go in `assets/lottie-src/` and `assets/rive-src/`.

The chat drawer inserts approved emoji or sends an animated stamp using the existing sticker wire format. The heart stamp uses the local Lottie artwork. The flame and thumbs-up use animated WebP. Rive is wired as a playback backend, with no authored `.riv` file in this pass. Motion slots are capped at 12 mounted players, and respect reduced-motion preferences. The root reaction overlay continues to handle the burst event bus.

## Picker

`EmojiPicker` follows WhatsApp: a search box, a tab per category that highlights as you scroll and jumps to its section on tap, recently used emoji (kept on the device, up to 24), then the categories in WhatsApp's order: Smileys, People, Animals, Food, Activities, Travel, Objects, Symbols, Flags. The bare skin-tone swatches are shown with People & Body.

Search runs on the CLDR display name, the short code, the name typed without spaces and the keywords. Ranking favours the emoji whose name ends with the query ("red heart" for "heart"), then names starting with it, then names containing it, then keyword matches. Names load only when the emoji tab is opened. Enter picks the first result and Escape clears the search.


## Native apps (Android, iOS)

Phones cannot sprite CSS, so the same artwork is cut into sheets the apps bundle:

```
bun run emoji:assemble && bun run emoji:names <CLDR dir>   # once
bun run emoji:pack            # -> apps/shared/emoji-pack/  (16 sheets of 16×16 cells, 96 px, ~10.5 MB)
```

`emoji-pack.json` is the catalog (every emoji with sheet, cell and WhatsApp tab), `emoji-pack-a<n>.webp`
the sheets, `emoji-names.json` the CLDR names and keywords. The folder is gitignored, like all the
artwork: a clone has to run `emoji:pack` before building, and both apps still build without it
(Android falls back to the system glyphs, iOS says the artwork is not bundled).

- **Android** (`mirror/MirrorEmoji.kt`): message bubbles and captions split text into emoji runs
  (longest match, so skin tones, flags, ZWJ sequences and keycaps stay whole) and draw each from the
  sheets as inline content; an emoji-only message goes large. "Emoji" in the composer's expression
  menu opens the picker: recents, category tabs, CLDR search; a tap inserts the character at the caret.
  Quoted replies, inbox previews and captions use the same artwork, and so does the draft box while
  the draft fits in its lines (a longer, scrolling draft shows the phone's own glyphs).
- **iOS** (`Pulse/Features/Chat/PulseEmojiPickerSheet.swift`): iPhone draws emoji with Apple's own
  font, which is the same artwork this pack comes from, so messages are left alone. The picker uses
  the sheets for its grid, tabs and search, and inserts the character at the caret.
