# Working in this repository

This project translates the FD2FSMB hack of *Fuurai no Shiren* (Super Famicom) into English. Read [README.md](README.md) first: it holds the inventory, the ROM facts, the hardware findings and the roadmap. This file only lists the rules and traps that are easy to get wrong.

It is written for any coding agent. `CLAUDE.md` just imports it, so edit this file only.

## Where things stand

**Step 6 is complete for Japanese v2.48.** The user confirmed [dungeon entry, save persistence and resuming a suspended adventure](README.md#console-test) on the SNES with FXPak Pro. The [Japanese round trip](README.md#japanese-round-trip) reproduces every byte. Step 7 is to port the English font and text engine. Read the disassembly's `docs/retranslation-risks.md` and `CHANGELOG.md` before touching text code.

Run `python3.11 tools/extract_text.py` to regenerate the [worklist and source data](README.md#translation-worklist). Run `python3.11 tools/reinsert_text.py` to verify the Japanese rebuild and `python3.11 -m unittest discover -s tools/tests` to check the text tools. Keep this baseline test intact and use a separate output for English.

Use `build/fd2fsmb-v2.48-np.sfc`. The author requires Japan Rev 1 (NP). The original Japanese release needs the wiki's v1.0 to v1.1 conversion patch first. The builder handles that in memory and verifies both revisions. The earlier crash was caused by applying FD2FSMB directly to v1.0. The README records the trace and 16 passing boot tests.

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

The folder is a git repository with no commits yet. Do not commit or push unless the user asks.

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
