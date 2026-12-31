# English patch 0.8.0

The [release image](verified-0.8.0.json) matches the [0.1.33 test image](verified-0.1.33.json) byte for byte. Emulator evidence below retains the build numbers used during testing.

Build 0.1.33 changes the [bonus results labels](../work/ui/results33/raw/198.png) only. The full dialogue screen comparison below is from 0.1.31.

The font update passed [all 9,923 screen comparisons](branch-screens-0.1.31.json) across 5,603 distinct layouts. The runner checked 5,680 dialogue placements across upper and lower windows. A fresh load from the Chapter 7 end save on a QA card reached the [six-line Chapter 8 guide](../work/ui/briefing31/30.png). The credit check used reconstructed textures. Gameplay and credits observations below retain their original build numbers.

All 9,923 identified story messages are translated. Across local builds the campaign checks reached all 22 chapters, the closing conversation and the credits. Chapters 10–22 used a separate assisted test route. Build 0.1.29 also tested the opening, music and viewer menus and Trial Mode. The optional menus used a memory-only test selection. Build 0.1.30 covers the credits and branch checks described below. A complete unassisted playthrough, every gameplay trigger and physical hardware remain unverified. Some staff romanizations are provisional.

The scanner found 16,059 runs of positioned glyphs and confirmed 15,664 rebuilt records in the image. This is a count of physical records, including repeated names and choices. Some entries are already Latin labels or debug records. The total excludes artwork, other packet formats and unclassified assets, so it cannot measure the percentage of the game translated.

| Archive | Found | Rebuilt | Retained | Examples |
| --- | ---: | ---: | ---: | --- |
| DATA02 | 199 | 199 | 0 | Short save titles, main menu labels, replay, system and card text |
| DATA03 | 800 | 788 | 12 | Original A–E markers, slash and arrow retained |
| DATA04 | 277 | 277 | 0 | Robot viewer, moves, controls and sound titles |
| DATA05 | 13004 | 13004 | 0 | 9923 dialogue messages, 3052 speaker labels, 29 tutorial and control records |
| DATA06 | 1779 | 1396 | 383 | 345 existing audio IDs and 38 grade or numeric markers retained |
| Total | 16059 | 15664 | 395 | See retained.json for each source ID |

The other DAT files have no matches to this particular packet signature. DATA00 contains the font and startup logic. DATA01 contains SCEI sequence and sound bank data. DATA09 includes effect banks and sprite packets. All 40 separate STR files and 32 VOF files consist of 16-byte records with consistent PS2 ADPCM headers. See streams.json. DUMMY0.DAT is entirely zero. The stream check does not identify individual spoken words. Executable title handling and UI texture checks are detailed below. Assets outside these formats remain unclassified.

The machine-readable [record inventory](record-coverage.json) links each of the 320 scenes to its rebuilt dialogue and speaker IDs. All 12,975 of those IDs are distinct. The 2,689 other rebuilt rows include interface, tutorial, controls and system text. No tracked row in the rebuilt set has empty text or an empty glyph list. See [build instructions](BUILD.md) for the texture survey scope.

## Script progress

Read and translated the 9923 messages in tables 0–319, with neighboring lines, speaker lists and branches. The preliminary character map is fallible. Checking the original tile corrected a two-versus-three reading during the Gundam launch. Uncertain original readings remain a source of possible errors. Independent review covered all 9,923 entries, including accuracy, voice, proofreading and line fit. Detailed review notes stay local because they may contain source text. Full in-game proofreading remains outstanding. Card entries 19 and 46 include continuation lines. The Cross and Circle button tiles were retained.

scenes.json is a candidate index of 320 pairs of arrays. 278 have sequential display commands. The remaining 42 have a different order or a special record. This count does not describe how many branches are playable. Inspect opcode 73 00 before assigning a buffer. All 320 have English entries. Duplicate source lines can share English wording and need review for speaker context. Table order differs from play order.

## Movie and image work

The ISO contains /MOVIE/SRWR0.PSS at byte 3405481984, 317014020 bytes. ffprobe reports 640 by 480 MPEG-2 at 29.97 fps and 368.60 seconds. The program stream contains one 368.672 s stereo PCM payload. The first speech detector pass found no speech. An unfiltered pass produced repeated low-confidence fragments near 0, 90 and 240 seconds. They do not establish spoken lines. work/ui/movie.png samples it every 20 seconds. The separate in-game radio scene uses the native timed dialogue layer. Its 21 English messages retain the original playback events. The script event offsets in scenes.json are byte positions, not seconds. The original movie bytes are unchanged.

The opening Pacific caption is translated. The 22 chapter cards, 23 locations and 32 objective graphics use native texture strips. The film16 contact sheets sample the stream every second. No narrative titles requiring a translation were identified. The speech detector cannot exclude all vocal content. The logo now has an English inset. A few shared texture fragments need further checks. The final scroll was checked on 0.1.27 and 0.1.28.

## Playtesting

Fresh boot of 0.1.12 in the muted PCSX2 runner without a memory card reached the first battlefield. See docs/route.txt and work/ui/test022. The no-card prompt, settings, opening scene, lab conversation, mission briefing, deployment help, confirmation, skip-save flow and initial battle sequence were exercised. Work/ui/battle017/2, 4 and 6 show the English HUD commands and Triangle help. The five main battle commands are in English in test022/289.png. At deployment, Right then Circle opens the end-briefing prompt. Left then Circle confirms. Cross on the save screen followed by Left then Circle continues without saving.

Selected captures include 205.png for the first briefing, 231.png for deployment, 236.png for confirmation, 242.png for the no-save choice and 283.png for the battlefield. Additional evidence from prior builds includes work/ui/talk/27.png, lab/17.png and fight011/21.png. The continued run cleared Mission 1 with three kills and 5,780 points. The isolated cardd12 test saved slot 01. Fresh loada12, loadb12 and loadc12 tests loaded the save and reached Siberia. At this point losses, trial mode, endings and real hardware were untested. No full-playthrough or complete subtitle claim is warranted.

## Additional battle and credit checks

Test022 includes the Tactics screen at 293, Mission at 299, Status at 303 and Route at 309. Follow-up state replays go12, gob12 and goc12 exercise movement, Assist and the first contact event. Voice cast names are romanized in 0.1.13. Original staff names are retained when their readings have not been verified. Two copies of the staff and cast sheets use the same pixel data. These earlier offline checks were followed by live scroll checks below.


## Additional verification

The 0.1.13 candidate in test023 cleared Mission 1 and reached the bonus screen at 1040. The final 0.1.13 build fixed an unrelated quote token and credit caption. Load13 resumed an ordinary save made on 0.1.12. Siberia13 through siberiaj13 reached the second chapter, confirmed the Northern Tundra deployment, made save 02, reached the Scout tutorial and opened the new Scout option in combat. Boot14 reloaded save 02 on 0.1.14, and saveb14 wrote file 03. New saves have English PS2 browser metadata. Existing files retain their original metadata.

The timing14 captures show each of the 21 radio cues. See radio-cues.json for approximate times measured relative to the first cloud image, with 20-field resolution. These times do not apply to SRWR0.PSS. See tools/movie_speech.py for local stream validation and the speech detector. The actual movie and the native introduction have different frames.

## Title and save tests

Boot15 at frame sample 27 verified the shorter Prep field on the selected Chapter 2 save. Preview16 at sample 11 shows the English inset over the original title mark. The eight copyright rows were reconstructed from the disc and the organization names translated. The fresh legal16 boot displays the English notices in samples 6 and 8. The compact text preview procedure and its limits are in debug_tools.md.

## 0.1.16 checks

The decoded ink bounds pass across 9,923 dialogue records. Of these, 6,005 use one line, 2,674 use two lines and 1,243 use three lines. The base-defense guide in 135.4 spans seven lines and fits the declared 540-pixel panel. See dialogue-bounds.json. The separate native preview selected the longest regular message by glyph count from each of the 320 scene tables. All 320 passed the screenshot comparison in preview16.json. The lowest normalized correlation was 0.8777. The lab preview does not establish branch order, voice sync, portrait or speaker accuracy.

The second16 clean boot loaded file 03, confirmed the Northern Tundra deployment, skipped saving and reached the timed mission. The m2 runs tested Scout, Assist, Pursue, Ranged, the Leo and Hizack targets, and the warning about two arrivals in the west. In m2j, one destruction is shown as '1 units'. Build 0.1.18 shows a space and the suffix down.

Legal16 boots the opening movie without pressing Start. The disc contains only SRWR0.PSS. Film16-1 through film16-4 sample the entire movie once per second, including opening production titles in English, environmental signage and no detected story captions. There is no independent confirmation of speech in the audio. The detector output includes implausibly repeated words and is insufficient for transcription. No subtitles have been burned into the video. Original music and video streams remain untouched.

## Campaign checkpoints

| Chapter | Build | Isolated card | In-game evidence |
| --- | --- | --- | --- |
| 1 | 0.1.12 | 01 end | goq12, cardd12 and loadc12 |
| 2 | 0.1.16 | 02 and 03 prep, 04 end | m2ac through m2ag, seven enemies defeated and 6,890 bonus |
| 3 | 0.1.17 | 05 prep, 06 end | m3n and m3q, four enemies defeated and 10,790 bonus |
| 4 | 0.1.18 | 07 prep, 08 end | fourth18 and m4j, seven enemies defeated and 10,260 bonus |
| 5 | 0.1.18 | 09 prep, 10 end | m5b and m5g, EVA tutorial, 17 enemies defeated and 14,370 bonus |
| 6 | 0.1.19 and 0.1.21 | 11 prep, 12 end | six19, team19, m6a and m6inv, supply and team composition. Prep21 and m6o through m6r, 15 enemies defeated and 6,480 bonus |
| 7 | 0.1.22 | 13 prep, 14 end | m7up, m7alt and m7j, upgrade, 20 enemies defeated and 7,410 bonus |
| 8 | 0.1.23 and 0.1.24 | 15 prep, 16 end | guide8/30 shows all seven lines of scene 135 entry 4. base8b/23 shows a clipped base name corrected in eight24/129. M8b shows the defense gauge. M8g shows 18 defeated, two allied losses and 8,870 bonus |
| 9 | 0.1.24 | 17 prep, 18 end | m9fix and m9a check Repair, m9b/23 confirms the Mobile Dolls objective and m9c/99 shows Zechs. M9zf/29 and 40 show Misato and the subsequent countdown. M9sg/19 shows 21 enemy losses and 11,310 points. Check25/90 shows the reserve list after a fresh boot |
| 10 | 0.1.25 | 19 prep | m10a/75 and m10ba/23 show North Osaka and the Mechasaurus objective. M10c/94 shows defeat and retry. Assisted route rt10win/19 and rt10save/7 reached the end and saved slot 20 on the route card |
| 11 | 0.1.26 | loaded 20 | rt11a/31 and 42, rt11b/33 and 90 show the fresh load, Misato, City deployment and Angel objective. Rt11rei/5, rt11ch4/9, rt11hit2/4, rt11shin/4, rt11p3/16 and rt11tryb/1 check both EVA pilots and their Specials. Rt12b/13 shows all three Angels defeated. Rt12c saved slot 21 |
| 12 | 0.1.26 | assisted | rt12e/78, rt12f/1 and 4, rt13/3 and 32. Mutropolis timer, Zechs, Akira, results and HV Inverter |
| 13 | 0.1.26 | assisted | rt13b/25 and 29 show the Getter deployment conversation. Rt13d/93 and rt13e/1, 4 and 7 show the Apsaras objective, Ginias, Shiro and results |
| 14 | 0.1.26 | assisted | rt14/124, rt14a/4, 7 and 10. Nambara Base, Dangel and Great Magma results |
| 15 | 0.1.26 | 22 end | rt15/124, rt15a/3 shows failure on destruction. Rt15b/3, 5, 7, 10 and 13 after setting HP to 10% show the stop sequence, confirmation of rescue and results |
| 16 | 0.1.26 | loaded 22 | rt16/28 confirms fresh boot. Rt16b/90, rt16c/4 and rt17/17 show Near Dakar, Flagship Dogosse Giar and results |
| 17 | 0.1.26 | 23 end | rt17/138 and rt17a/9 show the Industrial Zone mission and results for Fragment and Dark General |
| 18 | 0.1.27 | loaded 23 | rt18a/30 fresh load, rt18b/90 Wasteland, rt18d/28 canyon, rt18e/7 revised results help |
| 19 | 0.1.27 | assisted | rt19/124 Old City Ruins and the 50-unit objective, rt19a/3 reinforcements |
| 20 | 0.1.27 | assisted | rt20/15 shows 50 enemies credited for Chapter 19 after rerunning at 1 HP. Rt20/136, rt20a/1, 4 and 7 check Dai, Gore and Ryoma |
| 21 | 0.1.27 | 24 end | rt21/124, rt21a/6 and 9, rt21save/9. Inside the Swordian, mass-produced EVAs, results and successful save |
| 22 | 0.1.27 and 0.1.28 | loaded 24, saved 25 | rt22/28 and rt22b/90, rt22win/3, rt22save/7. Final battle with HP assistance. End28/34 and 38 checked the finale from 24. End28a/30 and 40 loaded the epilogue from slot 25 |

Check18 confirms that the longer Wing Zero Custom tag is in English at sample 92. The independent Special uses label at 78 is slightly blurred by scaling. The counter at 84 is neutral with respect to number. The sweep in preview16 uses the same dialogue tables as 0.1.18.

At 0.1.20, team20/77 and six20/5 show the corrected pilot list, deployment, standby and backup columns. Six20a/9 and 15 verify Uses and Kills in battle. Release remains local only.

Version 0.1.21 reads 1,230 menu records back from the image. They include 409 ally and 284 enemy labels, 352 moves, 66 specials, 52 objectives, 27 effect summaries, 21 item descriptions and 19 pilot strings. The limits are pixel widths inferred from menu captures. Prep21/47 and 49 independently show the long weapon names in Details.

The 0.1.22 credits montage is in work/ui/SC-en-0.1.22-credits{0,6,12}.png. The subsequent run through the epilogue verified scrolling.


## Assisted checks from Chapter 10

The route-card branch starts from a copy of the QA card after slot 19. The runner changes current HP in emulated RAM on this branch. Results from these sessions show which translated screens appeared. They cannot establish difficulty, event order, timing or completion without assistance. The distributed patch has no HP changes. The regular card remains separate. Starting with rt12f the --zero option allowed forced defeats for screen checks. Kills and points are unreliable here and many scenes were skipped.

For the 0.1.26 credits reconstruction see work/ui/cred26.png and the three SC-en-0.1.26-credits images. Compared the recording studio spelling to the [staff transcription](https://raido.moe/staff/ps2/ps2_super_robot_taisen_scramble_1.html). The English rendering Tai Studio is a transliteration of the abbreviated name on the original disc.

## Epilogue and credits

The 0.1.27 run missed the second part of Heero's speech in scene 286. On 0.1.28, end28a loaded slot 25 from a fresh boot. End28b advanced the conversation with Circle. End28c captured frames at intervals of 48 fields without controller input. See end28c/49 for Heero and end28c/133 for the final line. There were no emulator memory changes during this playback. The save came from the assisted route.

Run `py -3.11 tools/check_ending.py final30 final30c` to regenerate [the ordered visual comparison](ending-matches.json). The 135 dialogue rows of scenes 284–286 each matched a separate capture in order and in the assigned panel. Short punctuation uses a smaller crop. The only score below 0.8 was 0.7981 for an ellipsis in scene 285 entry 78. The three dots are visible in end28b/371. Roll28/0, 9, 13, 16, 24, 30 and 47 show the scroll through the return to title. The logo still includes original Japanese lettering.


The final 0.1.29 fresh boot in final29 loaded slot 25. Final29c/552 shows Heero's corrected line and final29c/636 shows the last line. All 135 entries passed the ordered visual check again, including the manually checked ellipsis at final29c/371. The final build also matched all 21 radio messages in order. See [radio matches](radio-matches.json) and [timing estimates](radio-cues.json). All 391 PNGs from samples 34 to 424 in timing29 were byte-identical to timing14. The lowest radio correlation was 0.8704.

## Optional menu checks

Postclear28 and roll28 show New Game, Load Game and Hard Mode. Hard28 reached the settings and first deployment. In a separate PCSX2 session with no memory card, the QA preview changed only the title menu count from three to five in RAM. These checks do not establish the normal unlock requirements.

The first preview revealed shared text in sound28/4 and viewmusic/3. On 0.1.29 all 38 titles fit the scroll in sound29 and vm29, including the viewer wrap at vm29/83. Moves29/7 shows Great Mazinger's three moves. See [list buffers](list-buffers.json) for the separate destinations. Trial29/37 and 94 show Trial Stage and the wave objective.

Trial29a and trial29b advanced through the waves using forced defeats, so the results at trial29c/5 are a UI test only. Trial29d/8 returned to the title without saving. Hard Mode was sampled at the start only. A normal unlock of Trial Mode and Extra has not been verified.

On 0.1.29 the width check covers 1,593 rows including viewer units, moves, both music lists and voice names. The menu lifetime check additionally verifies 115 compact rows in the two optional menu resources.

## 0.1.30 staff roll

The English staff table is in [staff.en.json](../work/translation/en/staff.en.json). Each credit texture occurs in both DATA00 and DATA05. The replacement keeps each texture's dimensions, format and offset. Reconstruction from disc covers 18 groups and 208 draw rectangles. All visible rectangles matched the emulator-tested candidate pixel for pixel after the unused Debugging, Guitar, Director and Keiji Oka cells were localized. The two disc images also matched byte for byte outside the atlases.

The ending route used a copy of the assisted QA card and the Chapter 22 end save. See final30, final30c and roll30 in work/ui. Frame final30c/671 shows the unit modeling staff, roll30/18 shows music, roll30/58 shows QA and roll30/116 shows the post-clear title menu. The original title logo includes Japanese lettering as part of its design.

Names were read from the original textures and checked against the [PS2 credit transcription](https://raido.moe/staff/ps2/ps2_super_robot_taisen_scramble_1.html). Some readings have corroboration, including [Kunihiko Aoto](https://www.mobygames.com/person/58206/kunihiko-aoto/), [Yasuharu Takanashi](https://www.mobygames.com/person/259659/yasuharu-takanashi/credits/) and [Tsuchita Goga](https://patents.google.com/patent/JP2004154356A/ja). Treat other readings in the staff table as provisional, particularly the QA, sales, support and animation names. Some split names use narrow lettering to fit the original cells.

## 0.1.30 alternate dialogue

[Scene audit](branches-0.1.30.json) lists message commands by offset, window and table index. The dispatch arrays give site, two selectors, operand, target and next offset. The audit checked 8,585 occurrences of the 73 2C A8 pattern across 153 scenes. Both offsets at each site are aligned and in range. The entire pre-table region matches the original after accounting for the two speaker-table address updates in each of scenes 5 through 319. An independent full-prefix scan found the 9,921 indexed standard commands and excluded 648 exact matches to three repeated data patterns.

The audit checks both sides of each dispatch against the original bytes. It also checks the live storage ranges for each side within each scene. Scene 135 entry 4 uses a dedicated panel command. Scene 307 entry 0 is a development message without a standard display reference. It was included in the lower-window rendering test. The 42 scenes with nonsequential references include changes of speaker, reordered calls and these special records. They contain 1,958 table entries in total.

[Screen comparisons](branch-screens-0.1.30.json) cover 9,923 records. The test used 2,482 upper-window layouts, 3,198 lower-window layouts and one separate guide. Repeated glyphs with the same positions and flags share a sample in the same window. The minimum normalized correlation was 0.8017. Guide30/30 matched at 0.8908. The guide used an older Mission 8 state with the final test disc.

An exploratory single-window run returned an error at emulator shutdown after writing the results. The separate final-disc runs for both windows exited normally. The upper window needed more time to finish revealing the text. Its first 100 layouts were retested after a longer wait. The recorded results use those replacements. Punctuation-only lines use a smaller comparison area. The six dots and two mixed punctuation variants also passed a separate check using the native decoder.

These emulator comparisons test the translated glyphs in an active window with a fixed portrait. They do not reproduce the gameplay leading to each line. Trigger reachability, transitions, timing, concurrent scripts and contextual speaker pairing across all possible routes have not been exhaustively tested.
