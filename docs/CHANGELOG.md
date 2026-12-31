# English translation changelog

## 0.8.0

First public English patch for the Japanese PS2 disc SLPS-25296. Includes all 9,923 identified messages, menu and battle text, translated graphics and credits. The English ISO matches local test build 0.1.33 byte for byte. The full xdelta omits local filenames and supports Retro Trans Automatic. No earlier public version or incremental patch exists.

## Repository setup

Added the project overview, attribution and license terms. Inventory creates its working directories and inspection skips the optional settings mockup when its local background is absent. A clean export reproduced the verified 0.1.33 ISO and passed the xdelta round trip. No new game build or release.

## 0.1.33

Aligned the five green bonus labels in one column and centered them vertically against the points. The stepped border shifts each row by a different amount. Adjusted the moving and settled sprite positions and widened the spaces between words. Only position fields in 17 sprite packets differ from 0.1.32.

Replayed Chapter 1 with the same HP assists in muted PCSX2. In the [new capture](../work/ui/results33/raw/198.png), the five left edges measure 106, 106, 107, 107 and 107 pixels. The [previous capture](../work/ui/results32/raw/198.png) measured 107, 103, 99, 98 and 102. Capital centers are within one pixel of the score centers. The run awarded 7,900 points and reached the save screen. Disc readback, bounds, branch structure and xdelta round trip passed. Physical hardware remains untested.

## 0.1.32

Fixed the uneven type sizes flagged in playtest image #123. The five green bonus rows now share a Source Sans 3 Bold size and baseline. Clear and Time use the same scale as Enemy Losses, Ally Damage Taken and Ally Losses. The yellow Total and numerical columns retain their original emphasis.

Replayed Chapter 1 in muted PCSX2 from fresh boots with copied cards and the same HP assists on [0.1.31](../work/ui/results31/raw/198.png) and [0.1.32](../work/ui/results32/raw/198.png). Both runs awarded 7,900 points and reached the save screen. Verified all moving and settled label masks, compared the five settled rows with PCSX2, and confirmed that only six texture cells and results packet data changed. ISO readback, layout checks, branch structure and clean-disc xdelta round trip passed. Physical hardware remains untested.

## 0.1.31

Switched 74 Latin, digit and punctuation tiles to Source Sans 3 Semibold. Source Sans 3 Bold replaces Arial Bold in generated menu, badge and credit graphics. Both weights and the [SIL Open Font License](../tools/fonts/source-sans-3/LICENSE.md) are bundled with the tools. Recalculated proportional spacing and wrapping. Original button symbols, tile addresses, packet formats and archive sizes are unchanged.

Verified the boot font against PCSX2 RAM, [compared simulated and captured dialogue](../work/ui/font31/comparison.png), checked 15,664 rebuilt records and all 320 scene structures, and tested both dialogue positions and the Chapter 8 guide. The 9,923 record comparisons passed with a minimum normalized correlation of 0.8505. Checked both credit archives and all 208 sampled rectangles against 0.1.30 for missing or newly blank content. Some names remain compressed in narrow cells. The [xdelta round trip](verified-0.1.31.json) matched the candidate. No physical PS2 test.

## 0.1.30

Three-stage PCSX2 playtest cleared Chapters 1 to 3 with HP assists, tested defeat, retry, timeout and saved progress, then reached the City briefing. Both observed UI overlaps reproduced on the Japanese disc. No patch changes.

Romanized the remaining staff names and translated the remaining labels in both copies of the credit textures, including unused cells. Kept the original texture dimensions, program code and disc layout from 0.1.29. Some name readings are provisional. Replayed the 135-message ending and credits to the title screen. All 208 visible rectangles matched the tested roll after the final unused-cell cleanup.

Verified the xdelta on the clean source, all 15,664 rebuilt records, the retained inventory, both save title forms, menu widths and buffer ranges. Added a comparison of all 320 scene prefixes and 8,585 dispatch sites against the original disc. Checked 9,923 dialogue records through 5,681 panel and layout comparisons in PCSX2. These tests cover alternate text and preserve the original dispatch data. Gameplay conditions for every branch and real hardware remain unverified.

## 0.1.29

Fixed overlapping decoded music titles in Sound Select and Robot Viewer. Both menus now have thirteen separate buffers for ten or fewer visible rows, including wraparound. Some track titles use short English display names. Narrowed long viewer unit and attack labels. Viewer move lists use four additional buffers for consecutive moves. The extra menu test runs with no memory card and does not change game unlocks in the patch.

The xdelta applied to the clean source matched the rebuilt image. All 15,664 tracked rows, 395 preserved rows, 9,923 dialogue layouts, 1,593 menu bounds and both save title forms passed. Checked the music lists, a move list, Trial Mode through results, and loading the Chapter 22 end save. Added the list lifetime check and audio block inventory. Fresh playback matched all 21 native radio cues and all 135 epilogue messages in order.

## 0.1.28

Shortened Heero's first sentence in the timed epilogue. The 0.1.27 capture ep27f/44 ran out of time before his second sentence. Ep27short/50 verified the shorter first line allowed the second to display without changing camera, audio or event timings. The revised line retains his warning about endless war, and the next line still calls for breaking that cycle.

## 0.1.27

Clarified the nonlethal objective in Chapter 15 after checking both outcomes. Changed the results explanation to count enemies defeated, including disabled EVAs. The analog-stick replay input supports aiming during Specials.

Patch reconstruction, disc comparison, 15,664 records, 1,254 bounded menu labels, title formats and 9,923 message layouts passed. Rt18a loaded slot 23 from a fresh boot.

## 0.1.26

Translated Tai Studio in the recording credits and three sales staff affiliations in both copies of the staff textures. Personal names whose readings cannot be established retain the original lettering. Added a separate emulator route card and optional HP assistance for test sessions only.

## 0.1.25

Shortened the withdrawal command after m9swap/13 showed an overlap with the reserve list. The help text continues to describe replacements. Re-extraction, binary comparison, patch reconstruction, memory-card title checks and dialogue and menu bounds passed.

Fresh boot loaded slot 17 and showed Withdraw clear of EVA 00 Mod. Loading slot 18 opened the next briefing. Chapter 10 reached the battlefield from slot 19 prep.

## 0.1.24

Abbreviated two base labels to Photon Lab and Nambara. Replaced the F marker with BD for Base Defense. The 1,254 records in menu-bounds.json pass including all 24 base names. The disc comparison and xdelta round trip passed. Fresh boot eight24 loaded the end of Chapter 7, checked the full label at 129 and saved the defense deployment to slot 15. M8b/23 and 25 show the translated mission goal and Base Def bar.

## 0.1.23

Translated the alternate icon.sys title prefix, preserving the format placeholder and fixed allocation. The initial build failed readback because the executable hook restored the old template. Both edits now share one executable write. Check_titles.py re-read both title templates and found no remaining matches to the executable kana heuristic. The full binary verification, xdelta round trip, dialogue and menu checks passed.

## 0.1.22

Moved six company suffixes after their names by translating the horizontal positions of twelve existing credit sprites. Reconstructed all eighteen groups from the built disc and checked the company section at work/ui/company22.png. Unconfirmed personal name readings retain the original spelling. The byte comparison, glyph checks and patch reconstruction passed.

## 0.1.21

Fitted long move, special and unit labels to narrow menu columns. Measured 1,230 menu records from disc using tools/menu_bounds.py. All passed. Checked the multi-hit star after Mazinger Blade Combo in prep21/47 and the Getter Axe Combo and Tomahawk Boomerang in prep21/49. Slot 11 loaded through Supply, Teams, Deploy and Items into the wasteland battle. The xdelta round trip and comparison against the source passed.

## 0.1.20

Replaced the split team names with complete labels and separate assignment markers. Fitted Combattler V's full crew inside the pilot panel. Both 0.1.19 and 0.1.20 passed the disc comparison and xdelta reconstruction. Loaded slots 10 and 11 in separate fresh boots on 0.1.20. See team20/77 for all five names and six20a/9 and 15 for the sharper Uses and Kills labels. Added an idle detector to observe.py and explicit SC_QA_ISO selection to both QA runners.

## 0.1.19

Aligned upgrade and pilot labels with the in-game level counters. Corrected EVA capitalization in chapter banners and guide text. Allocated separate 27-pixel cells to Kills and Uses. The fresh boot in six19 loaded slot 10. Team19 confirms the column fix. The long pilot list for Combattler V still extends beyond its backing panel.

## 0.1.18

Replaced the isolated Wing Zero Custom map badge and separated the Special counter from Kills. Added a space before down in mission statistics. The disc and xdelta verified. Fresh check18 loaded the Mission 3 deployment from slot 05 and displayed Uses at 78, the count at 84 and the new badge at 92. Fresh fourth18 resumed slot 06 and reached the city deployment. The Uses label is soft because it scales a 15-pixel texture to 34 pixels.

## 0.1.17

Changed the Mission panel suffix to down after testing singular and plural counts. The rebuilt ISO and xdelta passed full verification. Load file 04 on the isolated card to reach Chapter 3. The deployment list, Repair Kit, new tactics tutorial, special charge prompt and combat were exercised. The special counter uses a shared fragment of Kills and requires an independent label.

## 0.1.16

Raised the contrast and height of the English logo inset. Revised dialogue in sc173 and sc285. Added a nonpersistent dialogue preview and screenshot comparison tool. Passed re-extraction, verification and delta decoding. The fresh boot in preview16 shows the inset at 11 and the opening lab at 53.

## 0.1.15

Translated the copyright labels, added the English game title to the frame of the original logo, and abbreviated the file-list location to Prep. Fresh boot15 shows the selected location fits and file 03 reopens deployment. Verification and the delta round trip passed. The English inset clips vertically and needs a taller background.

## 0.1.14

Changed results to Enemy Losses and Ally Losses. Updated the PS2 browser title for newly created files and retained the full-width slot number and 20-byte line break. An early candidate overwrote the title during executable relocation. The merged executable passed the clean-disc verification and xdelta round trip. The timing14 run sampled the opening captions on the earlier candidate. Fresh boot14 on the corrected build loaded the Chapter 2 save. Saveb14 created slot 03 with the English browser title. The in-game Pre-Battle field clips near the selection arrow.

## 0.1.13

Completed the independent dialogue review through row 9922. Applied the remaining batch proposals with an apostrophe correction in sc060 row 29 to preserve controller glyphs. Updated HP, EN, Assist, movement, deployment, equipment details, viewer labels, bonus results and voice cast credits. Fixed the offline credit preview to show all 640 pixels per column. Added isolated memory card support and recorded the Mission 1 route. The test card saved and loaded the first chapter on 0.1.12. The first 0.1.13 candidate failed token parity. The corrected candidate passed 15,664 packet checks and the full xdelta round trip.

## 0.1.12

Applied 110 dialogue review edits through row 1279 and standardized EVA capitalization and Zechs's rank. Added an English sprite alphabet for battle map labels and translated staff roles, cast character labels and company credits. Fixed Chapter 1 texture seams, deployment Unit spacing, the Tactics headings and Mission panel. Xdelta round trip passed. Muted test022 reached the first battle, go12 issued route and Assist orders, and goc12 reached enemy contact. HP and EN headings, the Assist indicator and terminology need follow-up. Personal credits with uncertain readings retain the original names.

## 0.1.11

Translated 157 location, chapter and objective strips across both copies of the campaign resources and the mission start, clear and fail graphics. Fixed clipped Map and Assist. The delta round trip matched. Muted test021 shows the opening location at 22, chapter at 190, deployment at 231, first mission goal at 281, combat menu at 289 and help at 291. Minor texture seams and the Unit label need spacing adjustments. tactics11 shows incomplete status labels.

## 0.1.10

Translated the first set of bitmap labels on seven DATA00 pages. Repacked the 19 deployment names and adjusted the Move and Tactics sprites without growing the original packets. Verified the xdelta round trip and text records. Fresh muted PCSX2 run test020b shows Deploy and both names at 231, Save at 242 and five commands at 289. The Map Name caption clips and several composite labels still need work.

## 0.1.9

Added 3,593 messages in tables 85–284. All 320 indexed dialogue tables now have English. Shared identical lines within a display slot and retained native packets for entries without a display command. Checked every rebuilt record and compared all 395 retained records to the original. The 1,901,367-byte delta recreated the ISO exactly. Muted test019 reached the first battlefield. Graphics, full editorial review and later playtesting remain open.

## 0.1.8

Added 1,361 messages in tables 28–74 and 76–77, corrected the pause in the Ark sequence and centered tutorial text. Verified 12,071 rebuilt records and the delta round trip. Muted PCSX2 test018 reached the first battlefield. See 224.png for the revised tutorial.

## 0.1.7

Translated the remaining scanned chapter, title, replay, sound menu, control and tutorial records, plus the final Ark sequence and combat tables 285–319. Rebuilt 10,710 records. The xdelta produced an exact match. Muted PCSX2 reached the first battle. Verified the deployment tutorial in test017/224, help prompt in test017/278 and live contextual help in battle017/6. A pause in scene 285 was found one entry early after this build.

## 0.1.6

Added scenes 26–27, weapon and equipment lists, combat alerts, orders, results and the robot viewer. Corrected map name alignment. Rebuilt 6,779 records and verified the patch round trip. Test016 reached the first battlefield. The roster artwork is still Japanese.

## 0.1.5

Translated dialogue tables 21–25. Added 1,155 records for maps, unit and pilot lists, attacks, items, objectives and related descriptions. Confirmed 5,544 records and reproduced the ISO with xdelta. In test015/231 the English map overlaps the heading and the deployment roster remains Japanese.

## 0.1.4

Translated tables 17–20 and 75. Rebuilt all 3,052 speaker labels while preserving unprocessed dialogue. Verified 4,107 records, the patch round trip and the opening through the first battlefield.

## 0.1.3

Translated tables 5–16 and added overflow support to the EE decoder. Verified 867 records, the patch round trip and the opening through the first battlefield. A separate temporary state tested two table 11 messages in the opening scene.

## 0.1.2

Added twelve briefing and deployment help messages, eleven prompts and two confirmation choices in DATA03. The prompts include unit placement, team selection, upgrades, item limits and proceeding to the save screen. Preserved the controller glyph pairs. The underlying map, menu artwork and unit database still contain Japanese.

## 0.1.1

Added 69 messages and 18 speaker labels in seven Mission 1 event tables. Included alternate responses to battle losses. Moved speaker pointer tables to the end of their respective script allocations after checking both opcode references. Rechecked all 373 inserted records and reproduced the ISO by applying the delta to the original source. Tested the English mission briefing, skip-save prompt and battle opening.

## 0.1.0

Identified the Japanese SLPS-25296 revision 1.03 disc. Indexed 16,059 native glyph runs. Built an English proportional typesetter and an EE decoder for compact dialogue. Added both sets of card prompts, game options and five scenario tables. Verified 286 records and a clean delta round trip. Fresh boot reached the lab scene. Dialogue, UI and film coverage remain partial.
