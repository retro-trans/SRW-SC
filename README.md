# Super Robot Taisen Scramble Commander — translation project

An English fan translation of the Japanese PlayStation 2 game **Super Robot Taisen Scramble Commander**. The supported disc is **SLPS-25296**, NTSC-J, SYSTEM.CNF version 1.03.

## Contribute

Help proofread the dialogue, check staff name spellings, or test a mission on a PS2. Post findings in [Retro Trans on Discord](https://discord.gg/nZBZfTDfCP). Include your build number, chapter, the actions that led to the issue, and a screenshot if possible. For a wording change, include the speaker and the line you would replace.

## Play it

[English patch v0.8.0](https://github.com/retro-trans/SRW-SC/releases/tag/v0.8.0) includes the story, menus, battle messages, translated graphics and credits. The [results screen](work/ui/results33/raw/198.png) shows the latest alignment changes.

### Apply

In [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest), open **Automatic**, refresh the catalog, choose your clean ISO and apply the latest English patch to a new file. Supply your own clean, uncompressed ISO. Other editions and previously patched images are unsupported.

| Source | Release patch | Format |
| --- | --- | --- |
| Japanese PS2 disc SLPS-25296, 3,722,510,336 bytes | [SC-en-0.8.0.xdelta](https://github.com/retro-trans/SRW-SC/releases/download/v0.8.0/SC-en-0.8.0.xdelta) | xdelta3 |

With xdelta3 3.2.0 on your PATH, put the clean ISO and downloaded patch together in a separate directory, name the source `input.iso`, and use PowerShell.

```powershell
Get-FileHash input.iso -Algorithm SHA256
xdelta3.exe -d -s input.iso SC-en-0.8.0.xdelta SC-en-0.8.0.iso
Get-FileHash SC-en-0.8.0.iso -Algorithm SHA256
```

| File | SHA-256 |
| --- | --- |
| Clean ISO | `bb89a0b141801649dffacb0d0936d2e06761644591187bd068224dd213b69789` |
| Release patch | `567cd165a4121c2764bba45ccebc6dc31981383f7476c2b9a005c09e2865290e` |
| English ISO | `51c9ae73cbde1f154538e10f3f29412eb5496b374701e08aba5bd37dc651daeb` |

Back up your memory card. Tests used isolated cards in PCSX2. Compatibility with every existing save is unverified. Boot the patched disc fresh to avoid restoring old code or graphics from an emulator state.

## Check the translation

After building, search the text read back from the English ISO.

```powershell
py -3.11 -X utf8 tools/inspect_build.py "Choose a starting point"
```

The command prints matching record IDs and text. For example, the prompt above is `DATA03-000e4a50`. Use the same ID with `py -3.11 -X utf8 tools/catalog.py DATA03-000e4a50` to check the local source transcription. Confirm uncertain readings against the game. See the [font comparison](work/ui/font31/comparison.png) for examples of simulated and captured dialogue.

## Translate it

Follow the [build and editing guide](docs/BUILD.md). Start with the source ISO as the only ISO in the repository root. Run the first two commands once, edit the English files, then run the last three after each change.

```powershell
py -3.11 -X utf8 tools/inventory.py
py -3.11 -X utf8 tools/catalog.py
py -3.11 -X utf8 tools/build.py write
py -3.11 -X utf8 tools/inspect_build.py
py -3.11 -X utf8 tools/verify.py xdelta3.exe
```

For example, edit a line in [scene 005](work/translation/en/sc005.en.json) without moving entries or changing control tokens. Check meaning against the source, revise for character voice and clarity, then proofread in context. Only commit English-only translation exports. Keep the Japanese script and game files local.

## What is here

| Path | Purpose |
| --- | --- |
| [work/translation/en](work/translation/en) | English dialogue, menus, labels and credit tables |
| [work/glossary](work/glossary) | Terminology and speaker mappings |
| [tools](tools) | Disc inventory, graphics, text insertion and verification |
| [docs/BUILD.md](docs/BUILD.md) | Build steps, renderer details and PS2 risks |
| [docs/COVERAGE.md](docs/COVERAGE.md) | Review, testing and outstanding checks |
| [docs/verified.json](docs/verified.json) | Reference build hashes and record count |

## Using these tools

The core build was tested on Windows with Python 3.11, pycdlib, Pillow, NumPy and xdelta3 3.2.0. Install the Python dependencies with pip.

```powershell
py -3.11 -m pip install pycdlib==1.22.0 Pillow==13.0.0 numpy==2.4.6
```

Keep Python assertions enabled. The build writes to `work/output/`. Verification checks the modified regions and recreates the ISO from the patch. The optional emulator checks require a separate headless PCSX2 setup and local test data. See the guide for details.

## Do not sell this

Supply your own game. You may fork, adapt and share this work for noncommercial purposes with credit. Original tools use PolyForm Noncommercial 1.0.0. The English translation, documentation and patch contributions use CC BY-NC 4.0. See [the license and attribution instructions](LICENSE.md).

## Credits

- **pow** — project lead.
- OpenAI Codex assisted with translation, editing, tooling and emulator testing.
- [Adobe Source Sans 3](tools/fonts/source-sans-3) provides the English typefaces under the SIL Open Font License 1.1.
- [PCSX2](https://github.com/PCSX2/pcsx2) and the [headless runner](https://github.com/headless-emu/pcsx2) supported testing. [xdelta3](https://github.com/jmacd/xdelta) generates and applies the patch.
- [Staff roll reference](https://raido.moe/staff/ps2/ps2_super_robot_taisen_scramble_1.html) helped check the credits.

## Status

All 9,923 identified story messages across 320 scenes have English text and have gone through accuracy, editorial and proofreading passes. Full human proofreading in game is still open. Some staff name readings are provisional.

Assisted PCSX2 tests reached all 22 chapters and the ending across multiple builds. Screen checks covered 5,603 distinct dialogue layouts. Testing every gameplay trigger, an unassisted playthrough and physical PS2 testing remain open. See the [changelog](docs/CHANGELOG.md) and [coverage notes](docs/COVERAGE.md).
