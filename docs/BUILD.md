# Scramble Commander English 0.8.0

The only accepted input is the 3,722,510,336-byte Japanese PS2 disc SLPS-25296, SYSTEM.CNF 1.03, NTSC, volume SUPERROBOTWARS_SCRAMBLECOMMANDER. The SHA-256 recorded locally is bb89a0b141801649dffacb0d0936d2e06761644591187bd068224dd213b69789. No independent dump comparison has been made.

Overflow for small tables listed as font tail by build.py uses space in the loaded font after tile 1890, EE 0x62BBE0 to 0x62EA40 exclusive. The original placeholder tiles and padding appeared unused in the sampled states. Multiple active scripts could overwrite this shared space. The objectives assume one active objective per list. Sound Select and Robot Viewer reserve thirteen in-file buffers for up to ten visible titles. The viewer also reserves four independent move buffers. Run `py -3.11 tools/check_lists.py` to verify the pointer ranges and every cyclic ten-title window. These changes still need real hardware testing.

## Reproduce from the project root in PowerShell

Keep one original ISO in the root. The build uses Python 3.11, pycdlib, Pillow and NumPy. Pass the xdelta3 executable path to verify.py. Run without Python optimization because the tools rely on assertions.

```powershell
py -3.11 tools/inventory.py
py -3.11 -X utf8 tools/catalog.py
py -3.11 tools/build.py write
py -3.11 tools/inspect_build.py "Choose a starting point"
py -3.11 tools/verify.py xdelta3.exe
py -3.11 tools/strip_jp.py
```

To apply just the patch with xdelta3 3.2.0, use a new output filename outside the project root. Verify the result against verified.json.

```powershell
$source = (Get-ChildItem -File *.iso).FullName
xdelta3.exe -d -s $source work/output/SC-en-0.8.0.xdelta work/source/test.iso
Get-FileHash work/source/test.iso
```

## Editing English text

Run inventory and catalog first. Inventory creates the local working directories. Use the scene number in work/translation/en/scenes.en.json to locate a group. Edit that group's .en.json array without changing its order or length. Preserve controller symbols, explicit line breaks and formatting tokens. For other on-screen text, check the table keys in tables.en.json and image rectangles in art.en.json. Build without the write argument to catch layout errors before writing the ISO.

Review for meaning, then voice and clarity, then spelling and fit. Run strip_jp.py before committing. It exports any local unsuffixed working JSON into .en.json and can overwrite direct edits if both copies exist. Keep one authoritative copy. Only English exports belong in version control.

verify.py records the hash of the patch it creates. The release encoder disables the application header to omit file paths. Compare hashes against the versioned reference manifest. The checkout test with input.iso reproduced the reference ISO byte for byte.

## Bonus screen regression

Run `py -3.11 tools/check_results.py work/ui/results33/raw/198.png` on the settled Chapter 1 results. The test decodes the texture and both sets of sprite coordinates from the ISO, checks each row against its moving version and checks the visible left edges and score alignment in PCSX2. The original local QA run used HP assists. Emulator states, cards and local run logs are excluded from the repository. The full dialogue screen pass below was performed on 0.1.31. Dialogue data and fonts are unchanged in 0.8.0.

## Inventory and debugging

disc.json records ISO byte extents. inventory.py checks the disc digest, scans DATA archives and stores the glyph commands and original fingerprints under work/source. The record name is the archive and its original hexadecimal offset. catalog.py adds a preliminary transcription, preserves paired controller glyphs as numbers and detects DATA05 dialogue and speaker arrays. The atlas transcription in tools/glyphs.txt is provisional. Consult the original bitmap for similar kanji and the numbered tiles for icons. Use catalog.py with a record ID or a substring for local lookup. Japanese script and binary dumps stay in ignored directories. The English-only files are under work/translation/en.

build.py without write generates previews and checks the table budgets. inspect_build.py reads the rebuilt ISO, checks glyph sequence, table offsets, line breaks, icon counts, coordinates and destination bounds. The original-to-rebuilt index is inserted.json. verify.py compares every byte outside edited regions with the input and checks all edited regions against the builder. With xdelta3 it also decodes a fresh image and compares the full digest.

## Renderer and hardware risks

DATA00 offset 0xA800 contains native 20 by 18 pixel tiles, two 4-bit samples per byte, low nibble first. tools/ofl_font.py replaces 74 tiles using Source Sans 3 Semibold, sampled at eight times the final height, with coverage levels from zero to five. Tile positions and the 180-byte stride are unchanged. Each 80-byte command carries a byte offset into the font, a GS packet and two vertices. Flag 16 starts a new line. The terminator occupies 16 bytes. Horizontal units are sixteenths and vertical units are eighths of a displayed pixel. The converter measures ink, inserts proportional spacing and emits coordinates directly. The 640 by 480 PCSX2 output filters edges more than the preview. When the optional local background work/ui/check010/16.png exists, compare work/ui/options-sim.png with a live settings capture. The simulation replaces the heading, labels and button text on an earlier captured background. Other table previews use a black background.

For DATA05, the new record stores a negative count including the sentinel, a negative offset from the destination or a positive absolute EE address and 16 bytes per glyph. The two dialogue positions get separate temporary buffers inside their loaded DAT when space permits. Their sizes include a full 80-byte sentinel. Names use independent ordinary records. No files grow. No additional EE RAM, emulator cheats or special BIOS hooks are required by the patch.

The patch changes calls at EE 0x14AE48, 0x14B7B0 and 0x17DC38. The decoder at 0x5C6988 occupies 120 bytes in the second ELF load segment immediately before .sbss. The segment file size increases to 0x402900 while its memory size stays unchanged. Original nonnegative commands and -1 use the stock routine at 0x14AC50. The decoder depends on this particular executable, aligned script allocations, the PS2 loader preserving those bytes and one live string per dialogue position. Real hardware has not been tested. Check for buffer reuse during interruptions or rapid skips. A physical console may handle loader padding or memory timing differently. Do not use important saves for testing.

## Muted headless test

tools/play.py uses the local PCSX2 headless runner and an isolated temporary profile without a memory card. No audio reaches the speakers. Supply a fresh run directory each time. Commands use a frame count followed by optional comma-separated buttons. A dump saves the RAM and the matching state. The following replays the final fresh-boot test.

```powershell
$route = (Get-Content docs/route.txt -First 1).Split(' ',[StringSplitOptions]::RemoveEmptyEntries)
py -3.11 tools/play.py ("test-" + [guid]::NewGuid()) work/output @route
```

For isolated checks use tools/replay.py with a new run name, a matching state relative to work/ui and frame commands. Avoid restoring an old build for verification. tools/probe.py ed10 watches the original first slot record at 0x645B40 + 0xED10. It found the glyph count routine. Do not run another test while the runner is active.

Identical English strings may share a compact packet within the same display slot. Entries without a known display command retain the native packet layout. Scene 135 entry 4 uses the wider guide panel. The verifier reads all retained source packets including their terminators and compares them against the clean disc.

Graphics builds use Pillow and Source Sans 3 Bold from tools/fonts/source-sans-3. Keep the accompanying LICENSE.md with the fonts and include it with any distributed patch. tools/texture.py remaps 4-bit PS2 pages loaded by 32-bit transfers. tools/labels.py checks the inverse mapping, writes in-place labels and repoints roster UV rectangles. Original sprite counts and packet sizes stay fixed. Extra parts use degenerate quads. Test these and the new texture coordinates on physical hardware.

For a separate build directory, set SC_OUTPUT before calling build.py, inspect_build.py and verify.py. The directory must exist. To reconstruct the staff roll, run py -3.11 tools/credits.py work/output/SC-en-0.8.0.iso.

For QA only, use --card before the test name in tools/play.py. This selects the project's work/emulator/qa-card folder. The BIOS format attempt failed in the runner, so a new blank 8 MB image was created with mymcplus 3.0.5 there. Never substitute a personal card. The runner remains muted. docs/mission1.txt uses the default no-card path. Each dump adds a RAM snapshot and emulator state.

For Chapter 6 team formation, the game draws numbers separately over the statistics. The stats table uses fixed column origins with scaled native glyph rectangles. inspect_build.py checks the ink bounds for each column. The Combattler V pilot list also uses a 288-pixel maximum. All other unscaled packets retain the original tile dimensions. Replay now selects the ISO matching build.py.

Run py -3.11 tools/menu_bounds.py after inspect_build.py to check moves, pilots, friendly and enemy names, special names, short effects, item descriptions and objectives. The tool measures the native texture ink within the final vertex rectangles. The width budgets are estimates from sampled menus. Other contexts can have different widths. The manifest is docs/menu-bounds.json.

Use py -3.11 tools/check_titles.py for the two CP932 icon.sys title templates. The survey detects runs of at least three double-byte characters with two adjacent kana in the executable. It cannot find all encodings or embedded graphics. The fallback prefix at ELF offset 0x4c3ea0 retains the %s placeholder and null terminator. Its runtime path has not been observed.

## Record and texture inventory

After verification use the following commands to generate docs/record-coverage.json. The report groups the rebuilt dialogue and speaker IDs by scene, checks for duplicates and empty records and counts the unique source texture samples found by each survey. The two surveys skip 256-square sheets in DATA00 because texture.py handles the main atlas separately. The source texture surveys are format-specific and include effects, portraits and models.

```powershell
py -3.11 tools/texture.py
py -3.11 tools/survey.py 0 1 2 3 4 5 6 9
py -3.11 tools/survey8.py 0 1 2 3 4 5 6 9
py -3.11 tools/coverage.py
py -3.11 tools/check_streams.py
py -3.11 tools/check_lists.py
py -3.11 tools/dialogue_bounds.py
py -3.11 tools/menu_bounds.py
py -3.11 tools/check_titles.py
```

## Playback and presentation checks

The saved routes in work/ui are local QA artifacts. Regenerate the comparison reports against the matching captures with the commands below. Use timing29 for the opening, final30 and final30c for the ending, and preview16 for the longest-message comparison. Reusing these screenshots on a later build only checks the compared glyphs. Always boot a new build independently.

```powershell
py -3.11 tools/check_ending.py --radio
py -3.11 tools/check_ending.py final30 final30c
py -3.11 tools/check_previews.py preview16
```

The opening and ending matcher samples each caption in script order. It uses normalized correlation against the decoded glyph masks, with a tighter crop for punctuation. Review weak matches visually. The menu preview and HP options are diagnostic emulator tools and are absent from the xdelta.

## Branch and credit verification for 0.1.31

After inspecting the built disc, run the following in order. The PCSX2 tools require the local headless runner, BIOS and OpenCV. Use a fresh capture directory for a new run. The guide comparison uses frame 30 from replaying the guide8 inputs on the 0.1.31 Supply screen (ofl31/end14.p2s, reached from slot 14 on a QA card copy). A save made after visiting the guide can skip it. These local QA files are separate from the patch.

```powershell
py -3.11 tools/verify_branches.py
py -3.11 tools/credits.py work/output/SC-en-0.1.31.iso
py -3.11 tools/dialogue_preview.py prepare font31
py -3.11 tools/render_branches.py font31 6000 --upper
py -3.11 tools/render_branches.py font31 6000
py -3.11 tools/check_branch_screens.py font31 briefing31
py -3.11 tools/check_font.py font31
```

The last two render passes use a disposable state. The runner loads the alphabet into the game's texture cache, then writes expanded glyphs to the active box in emulator memory. Blank tiles pad the test line to the maximum record length. Each unique layout is tested once per assigned box. The report maps scene and line number to panel, sample number and normalized correlation. The original event conditions are checked separately against the clean image. These steps do not test every flag combination or every change of speaker in normal play.

The optional check_credit_roll.py accepts an earlier candidate ISO and requires an exact match outside the two credit atlases and inside every displayed credit rectangle. Run this before discarding that candidate. The staff table stores texture number, left, top, width, height, vertical stride and an array of English labels.
