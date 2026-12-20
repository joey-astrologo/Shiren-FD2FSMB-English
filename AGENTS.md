# Working in this repository

This project translates the FD2FSMB hack of *Fuurai no Shiren* (Super Famicom) into English. Read [README.md](README.md) first: it holds the inventory, the ROM facts, the hardware findings and the roadmap. This file only lists the rules and traps that are easy to get wrong.

It is written for any coding agent. `CLAUDE.md` just imports it, so edit this file only.

## Where things stand

**Step 9 is in progress.** The user confirmed both the [Japanese baseline](README.md#console-test) and the [English pilot](README.md#english-console-check) on SNES with FXPak Pro. The [Japanese round trip](README.md#japanese-round-trip) reproduces every byte. The development build adds [six-letter names and rankings](README.md#names-and-rankings) and [item actions, descriptions and several Other screens](README.md#inventory-and-other-menus). The [Blank Scroll](README.md#blank-scrolls) spell list starts at ID 2624 and uses six letters. The [equipment seal tests](README.md#equipment-seals) cover eight slots and the Unseal menu. The [bestiary and ranking replay](README.md#bestiary-and-ranking-details) covers all four levels, preset records and equipment markers. The [dungeon replay](README.md#combat-and-dungeon-messages) checks combat, traps and sleep. Keep actor names within 99 pixels so attack ID 44 leaves room for damage. The [journal replay](README.md#run-history-and-dungeon-selection) covers history, stats and 47 choice windows. The scrambled dungeon name at IDs 3243 and 3358 is intentional. The [Valley Inn replay](README.md#valley-inn-dialogue-and-signs) covers Mugura, all 26 town sign IDs and selected longer conversations. Count `{next}` toward the four-line limit between clears. The [Bamboo Village replay](README.md#bamboo-village-and-companions) takes the stairs from 4F and talks to Pekeji in the shop. Keep the original pause and clear endings in story dialogue. The [Summit Town replay](README.md#summit-town) reaches Gaibara and Toshio from 7F. Preserve the variable reward names in IDs 2170 and 2535. The [later town replays](README.md#boulder-valley-and-cave-river-town) cover Surala, a courier and both town entrances. Keep text below the development title bank at ROM file offset `0x5E0000`. The [story replay](README.md#land-of-the-sun-and-story-captions) checks the Land of the Sun, the Golden City, the opening narration and ending captions. The [prompt tests](README.md#puzzle-and-editor-prompts) cover Fei, the trap editor and signed input. The [opening graphics](README.md#opening-graphics-and-title-screen) use native loaders. Keep the copyright tilemap attributes compressed to preserve boot timing. The [staff credits](README.md#staff-credits) end five bytes before the copyright tiles. The [dungeon title cards](README.md#dungeon-title-cards-and-floor-numbers) cover records 25–28. Keep the three-digit checks for Fei's puzzle 100. All [49 illustrated area cards](README.md#additional-area-cards) now use 233 of 240 cell slots. The [font and command audit](README.md#font-and-command-audit) covers the clear badges and menu bitmaps. The [item and trade replay](README.md#item-names-shops-and-warehouses) checks naming, payments, warehouse trades and storefront icons. Next, test filled pots, courier deliveries and warehouse storage across adventures. Review unexpected indices in `glyphs.tsv` against the rendered screenshot before changing the accepted set. Read the disassembly's `docs/retranslation-risks.md` and `CHANGELOG.md` before touching text code.

The user wants minimal SD card swaps. Use automated emulator tests for iteration. Bundle essential console checks into milestones, including the final playthrough, and request an earlier check only when hardware-specific evidence requires it.

Run `python3.11 tools/extract_text.py` to regenerate the [worklist and source data](README.md#translation-worklist). Run `python3.11 tools/reinsert_text.py` to verify the Japanese rebuild and `python3.11 -m unittest discover -s tools/tests` to check the text tools. Keep this baseline test intact. Build the separate pilot with `python3.11 tools/build_english.py` and run `python3.11 tools/test.py build/fd2fsmb-v2.48-english-pilot.sfc --cores`. The runner selects the English replay from the active lookup table.

For step 9 run `python3.11 tools/build_english.py --dev`, `python3.11 tools/test.py build/fd2fsmb-v2.48-english-dev.sfc --cores --menus`, `python3.11 tools/test_names.py`, `python3.11 tools/test_descriptions.py`, `python3.11 tools/test_spells.py`, `python3.11 tools/test_seals.py`, `python3.11 tools/test_bestiary.py`, `python3.11 tools/test_dungeon.py`, `python3.11 tools/test_journal.py`, `python3.11 tools/test_town.py`, `python3.11 tools/test_summit.py`, `python3.11 tools/test_river.py`, `python3.11 tools/test_story.py`, `python3.11 tools/test_prompts.py` and `python3.11 tools/test_trade.py`. Keep the pilot build for the older-save test. The old `--probe-ranking-sram` marks locations now occupied by name data and applies only to the Japanese baseline and pilot.

Use `build/fd2fsmb-v2.48-np.sfc` as the pristine Japanese baseline. The author requires Japan Rev 1 (NP). The original Japanese release needs the wiki's v1.0 to v1.1 conversion patch first. The builder handles that in memory and verifies both revisions. The earlier crash was caused by applying FD2FSMB directly to v1.0. The README records the trace and 16 passing boot tests.

| Script | What it does |
|---|---|
| `apply_ips.py` | Checks the NP and IPS hashes, writes `build/fd2fsmb-v2.48-np.sfc`, and prints what changed per bank. |
| `srm_matrix.py` | Boots a ROM in Mesen from four initial save RAM states. Confirm all four boot and inspect the screenshots. |
| `core_matrix.py` | Runs the same four states in the installed bsnes, bsnes 2014 Accuracy and Snes9x cores. |
| `boot_test.lua` | The Mesen script behind `srm_matrix.py`: logs the program counter and saves screenshots. |
| `crash_trace.lua` | Stops when execution leaves ROM and dumps the last 400 executed addresses. The starting point for the root cause. |
| `text_stats.py` | Historical estimate superseded by `tools/extract_text.py`. |
| `decode_notes.py` | Writes a UTF-8 copy of the author's notes, with repaired names, to `build/notes-utf8/`. Read the notes there. |

These are feasibility scripts, not the build system. Git ignores `build/`. Preserve the local input `build/shirento1.1.ips` or restore it as documented in README before rebuilding from v1.0.

Do not commit or push unless the user asks.

## The main rule

The finished game must be fully playable in English, and it must work on real hardware: a Super Nintendo with an FXPak Pro. Emulators are for testing only.

**If either looks impossible, stop and tell the user.** The project is paused or ended in that case; time must not be spent on something that will not run on the console. Concretely:

- When evidence suggests a condition cannot be met, report it with the evidence before doing more work. Do not quietly work around it, narrow the scope, or settle for "works in the emulator".
- Do not start work that sits behind a gate in the README roadmap until that gate has passed.
- Only the user can confirm a result on the console. Until they have, describe hardware behaviour as predicted, not verified.
- Treat any hardware-accuracy problem as a blocker, not a follow-up.

## Other hard requirements

- Never commit, upload or redistribute ROM files. The deliverable is a patch against the Japanese ROM.
- Do not modify the files under `roms/` or `fd2fsmb patch/`. They are the pristine inputs. Write derived files elsewhere.
- The disassembly in `../Shiren/shiren-revamp-fixes/` is a separate repository with its own history. Read from it freely; do not change it or switch its branch as a side effect of work here. Use `git show <branch>:<path>` to read another branch.

## Testing rules

- Run `python3.11 tools/test.py` for four Mesen boots plus the village, dungeon, suspend and restart replay. Add `--cores` for the RetroArch boot checks. See [Automated tests](README.md#automated-tests) for faster iteration, candidate ROMs and visual references.
- Review the PNGs for intentional text changes. Keep the Japanese reference unchanged. Verify hook addresses and replay timing when the English engine moves code. The English project's old seal test targets CPU address `$C4:9E2B`, which contains NOPs in FD2FSMB v2.48.
- Test in Mesen, which is hardware-accurate. Do not rely on Snes9x behaviour; the original hack only claims to work there.
- Run headless with `/Applications/Mesen.app/Contents/MacOS/Mesen --testrunner --timeout=<seconds> <rom> <script.lua>`. The scripts in `tools/feasibility/` show the pattern.
- Control save RAM explicitly. The old fill-dependent crash occurred on an invalid build. Mesen here defaults to random bytes. Write the `.srm` in `~/Library/Application Support/MesenCE/Saves/` before a run, under a unique ROM name, and delete test saves afterwards. Leave the user's own saves in that folder alone.
- The final patch must also work on emulators, from any initial save RAM contents. Run boot tests with save RAM pre-filled with `FF`, `00`, `60` and random bytes; a test that only passes with `FF` is a failure.
- A passing assemble or link proves nothing about text. Check rendered output in the emulator.

## Traps

- **Do not copy the old English leaderboard SRAM addresses.** They overlap v2.48 data, and the hack wipes bank `$B7` on boot. See [names and rankings](README.md#names-and-rankings) for the candidate storage and remaining tests.

- **Bank `$00` is not bank `$80`.** The hack makes the ROM ExHiROM. `$00–$3F:8000+` maps to file `0x408000+`, while `$80–$BF:8000+` maps to file `0x008000+`. Verify which copy the NP build executes before patching. The mapping table is in the README.
- **File offset versus CPU address.** State which one a number is. The author's notes use file offsets; the disassembly uses CPU addresses.
- **The author's files are Shift-JIS**, and several folder names under `fd2fsmb patch/` are mangled. Decode with CP932. The patch is in the folder that displays as ``ƒpƒbƒ` ``.
- **Shell commands containing Japanese text or backticks can fail or be refused** by an agent's command runner. Put such paths in a Python script and run that instead, or work from `build/notes-utf8/`.
- **The author's notes give IDs in decimal** in the `製作用/` files, and hexadecimal elsewhere.
- **`v1.1用雑情報まとめ/` describes the old v1.1 hack**, not v2. Do not take addresses from it.
- **Text pointers are 16-bit and the bank comes from the text ID.** Moving or growing text without updating the lookup code breaks every string after the boundary. See `docs/retranslation-risks.md` in the disassembly.
- Preserve the four overlapping text ranges, five gaps and the bank crossing at ID 2222. Use the explicit glyph spellings in `build/text/japanese.jsonl` for byte-exact encoding. See [reinsertion details](README.md#japanese-round-trip).

## Tools on this machine

- Assembler: `wla-65816` and `wlalink` (wla-dx 10.7a).
- Python: use `python3.11` or newer from Homebrew when a tool needs it; the system `python3` is 3.9.
- Ghidra 12.1.3 is installed but has no 65816 support without extensions. Prefer Mesen traces and the code/data logger for understanding code.
- Not installed: Node.js, .NET, the GitHub CLI, Flips, asar.

## Keeping the README true

When a finding in the README is confirmed, disproved or superseded, update it in the same change. Move answered items out of "Open questions".
