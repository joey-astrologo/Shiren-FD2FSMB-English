# Shiren FD2FSMB — English translation

An English translation of **FD2FSMB** ("Fushigi no Dungeon 2 – Fuurai no Shiren – Mild Balance"), a Japanese ROM hack of the Super Famicom game *Fushigi no Dungeon 2: Fuurai no Shiren*.

**Status (2026-12-19)** — Japanese v2.48 passed the [SNES and FXPak Pro test](#console-test). Step 6 is complete. Reinserting all 4,096 text IDs [reproduces the verified ROM byte for byte](#japanese-round-trip). Step 7 is to port the English font and text engine.

Use `build/fd2fsmb-v2.48-np.sfc`, built from verified Japan Rev 1 (NP). The old build used the wrong revision and has been renamed `fd2fsmb-v2.48.sfc.invalid`. See [the trace](#the-first-boot-crash).

## The main rule

Two things must both be true of the finished game:

1. **It can be played from start to finish in English.** That covers everything the player reads, including the systems and menus the hack adds.
2. **It works on real hardware**: a Super Nintendo with an FXPak Pro. Emulators are for development and the test suite only.

**If either turns out not to be possible, the project is paused or stopped.** No further work goes into something that will not run on the console. The roadmap is ordered so that the cheapest tests of these two conditions come first, and each is a gate: later steps do not start until it passes.

## Goal

- Produce an English version of FD2FSMB v2.48, reusing the existing English script and engine work wherever the hack left the original text alone.
- The deliverable is a patch (BPS or IPS) against the Japanese ROM. No ROMs are committed or distributed.
- **The final patch must also work on emulators**, whatever they put in save RAM at first boot. Keep the [first-boot tests](#hardware-findings) passing throughout development. Target emulators: Mesen, the bsnes family, and Snes9x.

## Verdict

The author specifies the 4,194,304-byte headerless Nintendo Power rewrite edition in the distribution's top-level `readme.txt`. The original Japanese cartridge release has the same size and a different code layout. The IPS contains no input identity check. Applying it successfully and reproducing the first build's hash proved only that the same bytes were produced.

The [FD2FSMB FAQ](https://w.atwiki.jp/hack_shiren/pages/42.html) links the [v1.0 to v1.1 upgrade IPS](https://www.mediafire.com/file/yvg8u0kf2k5lo4u/shirento1.1.ips/file). Applied to the local Japanese original, it produces the exact [NP revision hash](https://superfamicom.org/info/fushigi-no-dungeon-2-furai-no-shiren). The build script performs that conversion in memory before applying FD2FSMB. The crash on the wrong revision is explained.

The Japanese baseline runs on the user's FXPak Pro. English playability still needs testing. The two Japanese releases differ at 312,512 byte positions. Keep the original Japanese ROM as the reference for the English disassembly. Check code locations and text IDs against NP before porting anything.

## What is in this folder

| Path | What it is |
|---|---|
| `roms/Fushigi no Dungeon 2 - Fuurai no Shiren (Japan).sfc` | Japanese v1.0 input for the upgrade and reference for the disassembly. |
| `roms/*(Rev 1) (NP).sfc` | Optional direct NP input, located by hash. Skips the upgrade if present. |
| `build/shirento1.1.ips` | Local copy of the upgrade patch linked above. Restore it if cleaning the build directory and using the v1.0 input. |
| `roms/Mysterious Dungeon 2 - Shiren the Wanderer.sfc` | English reference ROM: the latest build of the `aeon-genesis-fixes` branch of the disassembly. |
| `fd2fsmb patch/` | The hack author's distribution, as extracted. Contains the patch and the author's notes. |
| `hack-source.md` | Link to the hack's wiki page. |
| `disassembly-sources.md` | Links to the disassembly repositories. |
| `tools/extract_text.py` | Decode all three Japanese tables, compare them by ID and link the local English reference. |
| `tools/reinsert_text.py` | Rebuild the Japanese text, pointers and bank threshold from UTF-8 and verify the complete image. |
| `tools/test.py`, `tools/tests/` | [Automated tests](#automated-tests) for startup, gameplay, text rendering and dungeon saves. |
| `tools/feasibility/` | The scripts that produced the findings below. |
| `build/` | Generated output: the patched ROM and a UTF-8 copy of the author's notes. Not committed. |
| `AGENTS.md` | Rules and traps for coding agents. `CLAUDE.md` imports it. |

The ROMs must stay out of any repository, and `.gitignore` excludes them. It also excludes the author's distribution, which should stay out of a public repository unless the author agrees. A clone therefore contains neither, and both have to be copied in by hand.

### Hashes (SHA-1)

| File | SHA-1 | Size |
|---|---|---|
| Japan Rev 1 (NP), required | `19e206b3aded81f47afc1608aa4e452f425244f1` | 4,194,304 |
| Japanese original, v1.0 | `e043f3096f0bd883644287344f18050ee43d69e9` | 4,194,304 |
| `FD2FSMBv2.48.ips` | `8891eec0e2902f3110efb7c1b773416f7eb615d8` | 2,268,554 |
| `shirento1.1.ips` | `bfdf28a8b006b3a1445fcf331c9b332fe47ee79d` | 405,934 |
| Verified NP + FD2FSMB v2.48 | `4dcf8311319a380f0e90b86baa80d88be7b4ac7b` | 6,291,456 |
| Invalid original + IPS, reject | `79bb0c3dfcbf86795fc4df85ace0ca10ba348cd7` | 6,291,456 |
| English reference ROM | `44bcf5f7a3373a472b33979fef975e84700b9e10` | 4,194,304 |

RetroArch's local `Nintendo - Super Nintendo Entertainment System.rdb` lists CRC32 `824AA6B5` for Rev 1 (NP), `AF5703EE` for the original and `06DA6FFF` for the separate Virtual Console release. Only NP is the specified input. The original's hash matches `shiren.sha1` in the disassembly. A clean build of [aeon-genesis-fixes at 332fcab](https://github.com/joey-astrologo/shiren/commit/332fcab25d0196866d8fc4b52cabadabdcc769b1) matched the English reference byte for byte. The older `shiren-aeon-genesis.sha1` in that branch differs from this build.

### The hack author's folder

The zip was extracted without Shift-JIS support, so several folder names are mangled, and one folder appears four times under different mangled names. All text files inside are Shift-JIS (CP932).

- **The patch** is `FD2FSMBv2.48.ips`, inside the folder whose name displays as ``ƒpƒbƒ` ``. That name is `パッチ` ("patch") read in the wrong encoding. A second, correctly named `パッチ` folder holds the rest of the patch documentation.
- **`製作用/`** ("for development") holds the author's working notes:
  - `領域.txt` — a 124 KB map of every ROM region the hack uses, with a description of each.
  - `台詞.txt` — how the dialogue pointer table is maintained.
  - `シレン (version 2).xls` — the author's spreadsheet of string addresses.
- **`Fuurai no Shiren　v2/`** (four mangled copies of this name) holds `.idn` and `.ini` files. These are structure definitions for BNE2, the binary editor the author used, and give the ROM address and field layout of each data table: items, monsters, traps, dungeons, seals, text.
- **`パッチ/文字コード.txt`** is the character code table for the game's text encoding.
- **`パッチ/メモリメモ.txt`** is the author's notes on RAM and save RAM addresses.
- **`パッチ/更新履歴.txt`** is the changelog. v2.00 was "remade entirely from scratch".
- **`v1.1用雑情報まとめ/`** is material for the older v1.1 hack. It does not describe v2.

The [hack FAQ](https://w.atwiki.jp/hack_shiren/pages/42.html) lists v2.48. Whether a later release exists elsewhere remains unverified.

### Related repositories outside this folder

| Path | What it is |
|---|---|
| `../Shiren/shiren-revamp-fixes/` | The disassembly, a clone of `joey-astrologo/shiren`. Branch `main` is the Japanese game; `aeon-genesis-fixes` is the English translation with bug fixes (head `332fcab`, 2026-11-24). About 117,000 lines of assembly; the main code banks are fully disassembled. |
| `../Shiren/wla-dx/` | Source of the wla-dx assembler the disassembly builds with. |

The disassembly's `docs/retranslation-risks.md` and `CHANGELOG.md` record text-engine pitfalls already found in the English work. Read them before touching text code.

Upstream sources:

- Japanese disassembly: <https://github.com/CelestialAmber/shiren>
- English branch: <https://github.com/joey-astrologo/shiren/tree/aeon-genesis-fixes>
- Extended Japanese disassembly: <https://github.com/JupiterW/shiren-sfc-disassembly>
- Hack wiki: <https://w.atwiki.jp/hack_shiren/pages/42.html>

### JupiterW disassembly review

Use [JupiterW main at 834058d9](https://github.com/JupiterW/shiren-sfc-disassembly/tree/834058d9ef23388818062c7140ae7c1aa6cef11e) as a reference for Japanese v1.0. Clean builds of that commit and `mass-disassembly` at `8870a97c` matched all 4,194,304 bytes of the original Japanese ROM. On main, both analysis tool test suites passed (238 and 68 checks). The main build also passed 1,200-frame Mesen boot checks with `FF`, `00`, `60` and seeded random SRAM. The experimental `feat/exp-agent-fanout` at `a6fc6a7f` failed to assemble because `UNREACH_00D049` is defined twice.

Check addresses against the linked symbols and actual bytes. For example, [code/dialogue.asm line 24](https://github.com/JupiterW/shiren-sfc-disassembly/blob/834058d9ef23388818062c7140ae7c1aa6cef11e/code/dialogue.asm#L17-L25) annotates an `RTL` at CPU address `$C1:0027`. The ROM has `PLP` there and `RTL` at `$C1:0028`. Also, the symbol `Data_ff1075` resolves to `$FF:1075` in Japanese v1.0 and `$FF:DCB5` in the English reference. Verify each location separately in NP and FD2FSMB.

Prefer selective label imports over a full merge into `aeon-genesis-fixes`. A default trial merge reported 13 conflicting files, eight of which already conflict with the Japanese parent at `0d404e4`. Favoring English conflict hunks left a broken graphics compressor and an unresolved `PackCharDisplayParams` reference. In a separate clean English build, renaming just five routines (`SaveWriteByte`, `SaveReadByte`, `SaveStreamInit`, `GetRandomInRange`, `TransferTileData`) preserved the exact English ROM. This checks output stability only. Verify each inferred name against its behavior before adopting it.

## What the hack does to the ROM

Measurements use the verified NP-based v2.48 image. The header at file offset `0x40FFC0` contains checksum `A224` and complement `5DDB`. The checksum matches the 6 MiB image with its last 2 MiB mirrored to 8 MiB.

Addresses below are file offsets unless written as `bank:address`.

### Layout

| | Base | With FD2FSMB |
|---|---|---|
| ROM size | 4 MB | 6 MB |
| Mapping | HiROM, FastROM (`$31`) | ExHiROM (`$35`) |
| Save RAM | 32 KB | 64 KB |
| Text IDs | 2,380 | 4,096 |

ExHiROM changes which file offset a CPU address reaches:

| CPU address | File offset |
|---|---|
| `$C0–$FF:0000–FFFF` | `0x000000–0x3FFFFF` |
| `$80–$BF:8000–FFFF` | `0x008000–0x3FFFFF` (upper halves) |
| `$40–$7D:0000–FFFF` | `0x400000–0x7DFFFF` |
| `$00–$3F:8000–FFFF` | `0x408000–0x7FFFFF` (upper halves) |

Two consequences matter:

- **`$00:8000` and `$80:8000` are no longer the same code.** File `0x408000–0x40FFFF` is a copy of the original bank `$00` code with only 17 bytes changed relative to NP. The hack's 763 changes to that code are at file `0x008000`, which is reached through bank `$80`. Code that runs in bank `$00` runs the nearly unmodified copy.
- **The cartridge header and vectors exist twice**, at `0x00FFC0` and `0x40FFC0`. The console reads the one at `0x40FFC0`.

### How much changed

The hack changes 225,317 bytes inside the NP release's 4 MB and adds about 565,000 bytes of non-blank data in the new 2 MB.

Each column compares against its own Japanese source. FD2FSMB is relative to NP and the English reference is relative to v1.0. The optional `apply_ips.py --compare` uses NP for both columns, so that report includes revision differences.

| Bank | FD2FSMB | English | Contents |
|---|---|---|---|
| `C0` | 26,222 | 4 | code |
| `C1` | 767 | 1 | code |
| `C2` | 15,999 | 0 | code |
| `C3` | 11,821 | 49 | code |
| `C4` | 1,402 | 1,151 | code, including text lookup |
| `C5` | 51,013 | 222 | code |
| `C6` | 4,407 | 80 | code |
| `D9` | 15 | 18,219 | |
| `DB` | 13,637 | 37,285 | |
| `DC` | 9,738 | 25,169 | |
| `FA` | 353 | 9,852 | |
| `FE` | 64,516 | 64,909 | text |
| `FF` | 25,416 | 57,011 | text |

Banks not listed are untouched by both, apart from 11 stray bytes the hack changes in `DF`, `F4` and `FB`. What `D9`, `DB`, `DC` and `FA` hold has not been checked; fonts and text graphics are the likely answer.

92,304 file offsets are changed by both the hack and the English ROM. Nearly all of the overlap is in `DB`, `DC`, `FE` and `FF`. The English engine changes in the code banks are small, but they sit in banks the hack also rewrote, so they must be ported by hand rather than merged.

### Text

- The text pointer table is at `0x3E0000` (`$FE:0000`) and holds 16-bit pointers only. The bank is derived from the text ID.
- In the original Japanese v1.0 game, IDs from 2275 up are in bank `$FF`; the threshold is stored at `0x3F1075`. The English build uses a different threshold.
- The hack extends the table to 4,096 entries, so text starts at file offset `0x3E2000` and ends at `0x3F6C09` inclusive. The v2.48 lookup at CPU address `$C4:B999` reads the pointer from `$FE:0000 + 2 × ID`. Starting at bank `$FE`, the loop at `$C4:B9AD` increments the bank for each threshold the ID reaches. The table is at CPU address `$FF:7000` (file offset `0x3F7000`, distinct from `0x3F5000` in the notes). Its words are `$08AF` and `$FFFF`. IDs 0–2222 use `$FE` and 2223–4095 use `$FF`.
- Mesen confirmed both banks at CPU address `$C4:B9BA`. The village sign resolved ID 2354 to `$FF:222F` and the villager resolved ID 2219 to `$FE:FECC`.
- The NP release has 2,380 IDs and switches banks at ID 2275. Its threshold table starts at file offset `0x3F1076`. Only IDs 169, 2160 and 2165 differ between the two Japanese retail tables. The hack retains all three NP changes.
- The decoder checks for an end marker at a token boundary. For example, the hack redirects the `FA` handler to CPU address `$4E:2000`. A little-endian operand of `$FFC0` or greater consumes both bytes, so `FA F9 FF FF` is one event followed by an end marker. `FD` takes a two-byte sound number. `FC 00` and `FC 7F` take an extra parameter.
- The font lookup at CPU address `$C4:B882` uses file offsets `0x4D0000` for glyph offsets and `0x4D0A00` for sizes. The main bitmap data begins at file offset `0x1C79D8`. Reading the glyphs resolved discrepancies in the author's map at indices `0285` (睡), `035C` (冶), `0407` (窯) and `040A` (貨). The extractor displays the katakana long vowel at `00B6` as ー. Distinct encodings can look identical, including the long vowels and the two 飢 glyphs.
- The 4,096 IDs contain 3,153 distinct encoded strings totaling 82,311 bytes when each unique string is counted once, including its terminator. Japanese v1.0 has 2,108 distinct strings totaling 63,613 bytes and NP has 2,108 totaling 63,614 bytes. Of the hack's IDs, 1,178 have no byte-identical v1.0 string at any ID.

English needs more room than Japanese, but space is not the constraint: the expansion has well over a megabyte free. The constraint is the lookup code, which assumes text sits in two specific banks.

### Translation worklist

Run this after preparing the Japanese inputs and the verified hack. The two extraction steps read the author's original files and write generated output under `build/`.

```sh
python3.11 tools/feasibility/decode_notes.py
python3.11 tools/extract_text.py
python3.11 -m unittest discover -s tools/tests
```

The extractor checks input hashes. It needs the Japanese original for comparison and either the NP dump or the upgrade IPS. Use `--upgrade PATH` for a non-default upgrade file. It reads the local English reference ROM and source at `332fcab` when available. Use `--no-english` to omit that comparison. The reference warnings and counts below assume the English inputs are present.

| Comparison | Same bytes at same ID | Changed at same ID | Additional IDs |
|---|---:|---:|---:|
| FD2FSMB vs NP, the hack's base | 2,126 | 254 | 1,716 |
| FD2FSMB vs Japanese v1.0, the English project's base | 2,123 | 257 | 1,716 |

**Start with `build/text/review.tsv`** for the 1,206 rows needing translation or investigation. The full `worklist.tsv` keeps every ID in order. Open both as UTF-8 tab-separated files. These are regenerated reports. Keep future translation edits in separate source files.

| Action | IDs | What to do |
|---|---:|---|
| Translate | 867 | Translate new material, including short labels and symbols. |
| Revise | 249 | Compare edited Japanese with the previous English wording. |
| Check match | 51 | An identical string exists at another Japanese v1.0 ID. Verify context before reusing it. |
| Reference review | 24 | Check 12 changes in variables, calls or sounds, seven changes to the final line break and five entries with no literal English text. |
| Layout review | 13 | Check overlapping strings, gaps and the bank transitions described below. |
| Glyph review | 2 | IDs 3243 and 3358 use glyph `046A`, which the author marks as garbled. Keep it explicit pending an in-game check. |
| Reuse candidate | 2,046 | Review context, mechanics and window widths when porting the English script. |
| Controls/icons | 61 | Preserve commands, variables, spaces and icons. Some dispatch to other messages. |
| Placeholder | 783 | Retain line-break-only and empty slots. |

The first six categories form the review queue. Counts are by ID, so repeated text can have several rows. `duplicate_of` points to the first identical encoding. `matching_v10_ids` lists all exact v1.0 matches. When several other IDs match, the worklist leaves the suggested English text blank and `english.tsv` provides each alternative. English ID 2380 is unrelated to the hack's first additional ID. The comparisons cover the main pointer table. Graphics, separate title fonts and text generated by code still need their own checks.

**Reinsertion details.** The UTF-8 files `original.jsonl`, `np.jsonl` and `fd2fsmb.jsonl` store decimal IDs, hexadecimal file offsets, decoded text, original bytes and layout information. Braced commands show operands in ROM byte order. For example, `{call:1709}` calls decimal ID 2327. Icon labels include the glyph index. Preserve these tokens, spaces and terminal line breaks.

- `overlap` counts bytes shared with the following ID. IDs 0, 182, 2905 and 3464 share 9, 1, 2 and 14 bytes respectively. In particular, ID 183 points directly to the end marker of 182, and ID 3465 points into the first command of 3464.
- `gap_hex` preserves 133 bytes following the terminators of IDs 183, 1673, 3401, 3465 and 4076. `gaps.tsv` decodes them separately, including a second shutdown message after ID 183. Their use outside the table is unverified.
- ID 2222 crosses CPU banks from `$FE:FFE4` to the byte before ID 2223 at `$FF:002C`. In the separate English ROM, ID 1879 has three `FF` bytes before its source continuation at `$FF:0000`. The report marks that discontinuity with `{bank-gap}`. Check the English renderer before porting it.
- All 111 pointer lookups in the Mesen replay agreed with the extracted addresses. The tests also confirmed continuous byte coverage, including the gaps and overlaps.

### Japanese round trip

With the verified Japanese image and decoded notes in place, run the following from the project root.

```sh
python3.11 tools/extract_text.py
python3.11 tools/reinsert_text.py
python3.11 -m unittest discover -s tools/tests
python3.11 tools/test.py build/fd2fsmb-v2.48-roundtrip.sfc --cores
```

The reinserter reads `build/text/japanese.jsonl`. Each row contains an ID, UTF-8 text and any overlap length or extra strings in a gap. It has no precomputed addresses, lengths or copies of the encoded messages. The extractor marks 55 alternate glyph spellings across the table. For example, plain ー encodes as `64` and `{glyph:B6:ー}` selects the other long vowel. The other alternate forms are `{glyph:F47204:飢}`, `{glyph:F0C2:中}` and `{glyph:F44C03}` for the Mamul icon. The encoder accepts only known glyph spellings and checks command boundaries by decoding each result.

The tool rebuilds the 8,192-byte pointer table at file offset `0x3E0000`, the 85,002-byte payload at `0x3E2000` and the four-byte threshold table at `0x3F7000`. Shared suffixes must agree with the next ID's prefix. The bank split comes from the first string **starting** in bank `$FF`, ID 2223. The original ROM supplies bytes outside those regions, including unindexed data after ID 4095.

All 6,291,456 bytes matched the verified Japanese image, SHA-1 `4dcf8311319a380f0e90b86baa80d88be7b4ac7b`. A mismatch stops the build before replacing `build/fd2fsmb-v2.48-roundtrip.sfc`. A previous successful output may still exist after a failure. This command is specifically for the Japanese baseline. The English port will need its own encoding, layout checks and output path.

The rebuilt image passed all 16 boot cases and the Mesen dungeon suspend and resume replay. All 20 text regions and all 48 RetroArch core screenshots matched the Japanese baseline.

## Hardware findings

### The first-boot crash

The original **wrong-revision** image failed in Mesen at frame 358 with `00` and `60`. A no-save boot also failed. `FF` happened to get through the intro. Random outcomes depend on the bytes. The following addresses are CPU addresses unless marked as file offsets.

1. In the original release, `$C3:F64E` seeds the random number generator (see `code/random.asm` in the disassembly). At file offset `0x03F65A` the IPS writes `80 BC 47`, the address of a monster notebook input routine identified by the author at file offset `0x47BC80`. On this revision it overwrites `B8 85 BC` in the middle of two stores. The CPU decodes `STA $80 / LDY $2847,X`, consuming the `PLP` opcode as an operand.
2. At frame 357 the seed calculation reads SRAM at `$B3:6002–6005`. The saved processor flags vary with the arithmetic. At `$C3:F65E`, `RTL` now pulls those flags as the low return address byte. The intended return is `$C6:0086`. Mesen traced `00` and `60` to `$00:8501` and `FF` to `$00:8502`. Even the apparently successful case returns to the wrong bank.
3. For `00` and `60`, execution falls into the callback removal code with X = `$0028`. `STX $19` at `$00:8533` writes `$28` instead of a valid callback list length (maximum `$08`). At frame 358, `$80:9B4A` pushes 20 entries, dropping SP from `$1EEE` to `$1EB2`. The next `RTL` lands at `$00:0001`.

On NP the same IPS record fills the operand of `JSL $47BC80` at CPU address `$C3:F659`. The seed routine starts at `$C3:F670` with both stores and the matching `PLP` intact. Mesen verified the return to `$C6:0086` at frame 357 in all four cases.

The playtime hook at `$4E:0280` reads `$B3:6000`, but the bad return above explains the observed failure. Do not patch out the hook, clear saves, or restore three bytes in isolation. Other IPS records also land on unrelated instructions in the original revision.

### What this means on an FXPak Pro

The user confirmed that the 6 MiB ExHiROM build with 64 KiB of SRAM boots and supports gameplay, saving and loading on the FXPak Pro. The initial `FF` fill remains a prediction from the firmware review (`src/memory.c` in `mrehkopf/sd2snes`). The console test did not measure the initial SRAM contents.

### Boot test results

All 16 runs of the verified Japanese NP build passed with no additional game code changes. Each ran for 3,000 frames (about 50 seconds) with the controller idle. All four initial states reached the same mountain scene within each emulator. Screenshots also show the opening text and forest scene. These are boot checks only.

| Emulator | FF | 00 | 60 | Random (seed 42) |
|---|---|---|---|---|
| Mesen 2.2.1 | Pass | Pass | Pass | Pass |
| bsnes 115 | Pass | Pass | Pass | Pass |
| bsnes 2014 Accuracy v094 | Pass | Pass | Pass | Pass |
| Snes9x 1.63 | Pass | Pass | Pass | Pass |

Mesen used unique temporary saves, checked the sample at CPU addresses `$B3:6000–6005` and logged the seed return. The three installed RetroArch cores ran directly through libretro in isolated processes. The [bsnes frontend](https://github.com/libretro/bsnes/blob/master/bsnes/target-libretro/libretro.cpp) manages its own file, so the runner supplies a temporary `.srm` for it. It injects bytes into the other two cores' save RAM buffers. Before injection, Snes9x supplied `60` and bsnes 2014 Accuracy supplied `FF` throughout. Each core updated the 32-bit seed at save file offset `0x6002` as expected for its input. The runner compares screenshots at frames 400, 1000, 2200 and 3000 and leaves them under `build/cores-*/` for review.

### Console test

**Passed on the user's SNES with FXPak Pro.** The user entered a dungeon and confirmed that a post-death save loaded after a full power cycle. In a second test, the user confirmed that suspending and resuming an active dungeon adventure worked. These results cover the Japanese v2.48 baseline. The English build still needs its own console tests.

FD2FSMB permits normal suspension **only on the first turn of a new floor**. The author restricted it because resuming after an action could cause bugs. See the decoded patch notes in `build/notes-utf8/パッチ/`, particularly `readme.txt` lines 74–76 and 111–134, `バグ・仕様.txt` line 6 and `風来日記.txt` line 17.

1. Take the stairs. On the next floor, before moving or taking any other action, note the floor and open **その他 (Other) → 冒険の中断 (Suspend Adventure)**. Avoid **冒険を諦める (Give Up)**, which ends the run.
2. Let the game and cart finish saving. Turn the SNES fully off and back on.
3. Load the same image, leave the difficulty unchanged and select **冒険の続きから (Continue Adventure)**. Confirm the same run resumes with its floor and inventory intact.

## Automated tests

Run from the project root after building the verified NP image. The tests use Python 3.11 and the local Mesen installation.

```sh
python3.11 tools/test.py                  # four Mesen boots and the gameplay test
python3.11 tools/test.py --gameplay-only  # quick replay while changing text
python3.11 tools/test.py --cores          # also boot all four states on three RetroArch cores
```

The Japanese v2.48 replay passed in Mesen 2.2.1. It uses controller input and starts with a private 64 KiB save filled with `FF`. The separate boot tests use all four [initial states](#boot-test-results). Each Mesen boot must return from the seed routine, run 3,000 frames and produce different screenshots at four checkpoints.

1. Create a diary, accept the default name, open the village menu and check the empty inventory message. Read the sign, talk to the villager, answer the question and walk into the dungeon.
2. On the first turn of 1F, select **Other → Suspend Adventure**. Start a new Mesen process with the resulting save and select **Continue Adventure**. Compare area, floor, coordinates, HP, hunger, 20 item counts and the floor layout, then reopen the menu. This route starts with no items. Equipment, seals, rankings and later floors still need separate scenarios.
3. Throughout both runs, check the order of key messages and compare each observed text pointer with the ROM table and expected bank. The baseline exercised 111 lookups across 67 distinct IDs. An automatic line wrap or page overflow fails this route. The Lua hooks and timing are specific to v2.48 and will need checking when porting the English engine.

The runner exits with a failure status on a mismatch. It prints the output directory under `build/regression-*/`. Inspect `new/trace.tsv`, `resume/trace.tsv` and their PNGs for the failing frame. The runner compares bright pixels in 20 selected screen regions with reviewed hashes in `tools/tests/japanese-v248.json`. A passing comparison covers only those regions. Full PNGs remain available for checking alignment, colors and surrounding text. Temporary ROM copies and Mesen saves are removed after each process.

Pass a candidate ROM as the positional argument. Intentional translations will change the hashes. Review the changed PNGs in Mesen before adopting the run's `visuals.json` as a separate reference with `--visuals PATH`. Keep the Japanese reference intact. The [console checks](#console-test) still require a person with the SNES and FXPak Pro.

## Tooling

### Installed and working

| Tool | Version | Notes |
|---|---|---|
| wla-dx (`wla-65816`, `wlalink`) | 10.7a | The assembler the disassembly uses. |
| Mesen | 2.2.1 (MesenCE, commit `20ba206c`) | `/Applications/Mesen.app`. Settings and saves live in `~/Library/Application Support/MesenCE`. |
| Ghidra | 12.1.3 (Homebrew) | Includes `analyzeHeadless`. No 65816 support out of the box. |
| OpenJDK | 21 and 26 (Homebrew) | The system `java` stub does not find them; Ghidra's launcher does. |
| Python | 3.9 (system), 3.11 and 3.13 (Homebrew) | |
| xdelta3 | | |

Not installed: Node.js, .NET, the GitHub CLI, Flips, asar.

### Headless Mesen

Mesen runs a ROM with a Lua script and no window:

```sh
/Applications/Mesen.app/Contents/MacOS/Mesen --testrunner --timeout=120 <rom> <script.lua>
```

- The script ends the run with `emu.stop(code)`; the code becomes the process exit status.
- `emu.takeScreenshot()` returns PNG data, and `io.open` works because script file access is enabled in the Mesen settings.
- Mesen loads and saves `<rom name>.srm` in `~/Library/Application Support/MesenCE/Saves/`. Tests that need a known save RAM state must write that file first.
- As configured here, Mesen fills fresh save RAM with random bytes, which is what exposed the crash.

The [automated tests](#automated-tests) use this interface.

### Mesen MCP server (for interactive AI control)

Choice: **[mesen-for-ai](https://github.com/paulomanrique/mesen-for-ai)**, not yet installed or tested here.

| Candidate | Why or why not |
|---|---|
| mesen-for-ai | Drives a stock Mesen binary through `--testrunner` and a Lua bridge, so nothing needs rebuilding. Its README refers to the same MesenCE 2.2.1 commit that is installed here. Exposes breakpoints, watches, traces, input, frame export and the code/data logger. Needs Python 3.11 or newer, which is installed. Small project (3 stars) but actively updated. GPL-3.0. Its README covers Linux and does not mention macOS, so expect some setup work. |
| [emucap](https://github.com/mcpads/emucap) | The most established option, with a stable 1.x release and Apple Silicon builds. Its emulator adapters use source patches, so it likely needs a patched Mesen build. The fallback if mesen-for-ai disappoints. |
| [mesen-lua-bridge-mcp](https://github.com/gareve/mesen-lua-bridge-mcp) | Runs arbitrary Lua in the Mesen window. Interactive only, and needs Node.js. |
| [mesen-mcp](https://github.com/crlsh/mesen-mcp) | A fork of the whole emulator. Would have to be built from source and kept in step with upstream. |

The code/data logger matters most. It records which ROM bytes were executed as code and which were read as data, and that is the input needed to disassemble the hack's new code.

The test suite should stay on plain `--testrunner` scripts. The MCP server is for exploration, not for tests.

### Ghidra

Ghidra needs two extensions before it can open this ROM, and neither is confirmed on Ghidra 12 or with ExHiROM:

- A 65816 processor module: [achan1989/ghidra-65816](https://github.com/achan1989/ghidra-65816), last updated March 2024.
- A SNES loader: [achan1989/ghidra-snes-loader](https://github.com/achan1989/ghidra-snes-loader).

[joshleaves/ghidra-snes](https://github.com/joshleaves/ghidra-snes) is a set of helper scripts for SNES work.

Treat Ghidra as secondary. The 65816 changes register width at run time, which static analysis handles poorly. The route proven on this game is Mesen's debugger and trace logs plus DiztinGUIsh, which generated the existing disassembly.

## Approach

Build on top of the patched ROM image and use the disassembly for labels and reference.

- The base for every build is Japan Rev 1 (NP) with the author's IPS applied, verified by hash.
- Text is extracted to source files and reinserted by our own tooling.
- Code changes are small assembly patches applied over the image.
- New hack code is disassembled only where the translation needs to change it.

The alternative is folding the whole hack into the disassembly so it rebuilds from source. That would mean reverse-engineering about 565,000 bytes of undocumented new code before translating anything, so it is deferred. Regions can move into real source over time.

## Roadmap

Steps marked **Gate** test the main rule. If a gate fails and no fix is found, stop and decide whether to pause or end the project before doing anything further.

1. **Set up the repository.** Done except for the first commit: the folder is a git repository, ROMs are ignored, and `decode_notes.py` produces the UTF-8 notes.
2. **Build a reproducible baseline.** Done for v2.48. Both the upgrade path from v1.0 and the direct NP path produce the same verified image.
3. **Verify first boot and fix any remaining crash.** Done for v2.48. [All four SRAM states passed](#boot-test-results) on all four tested emulators. The correct revision resolves the crash.
4. **Gate: the hack runs on the console.** Passed for Japanese v2.48. The user confirmed [dungeon entry, save persistence and resuming a suspended adventure](#console-test) on the SNES with FXPak Pro.
5. **Dump the text.** Done for Japanese v2.48. The [translation worklist](#translation-worklist) compares all 4,096 IDs against NP and Japanese v1.0 and links the English reference.
6. **Build the reinserter.** Done. The [Japanese round trip](#japanese-round-trip) reproduces all 6 MiB byte for byte.
7. **Port the English font and text engine** from the difference between the disassembly's `main` and English branches.
8. **Gate: English works end to end on the console.** With the engine ported and a small sample translated, English text must display correctly in each kind of text the game has: dialogue, the message log, item and monster names, menus, the hack's new screens, and name entry. Check it in Mesen and then on the FXPak Pro. This answers the English half of the rule before the bulk of the translation.
9. **Translate**, fix window and menu widths, and grow the test suite.
10. **Gate: full playthrough on the console** before any release, plus a boot-and-save check on each target emulator.

Any hardware-only failure found at any step reopens the question in step 4.

## Open questions

- Is v2.48 the latest release of the hack?
- What do banks `D9`, `DB`, `DC` and `FA` hold, and how do the hack's and the English patch's changes there conflict?
- May the author's notes be redistributed in a public repository?

## How the findings were produced

The original feasibility checks used the scripts in `tools/feasibility/` on 2026-12-19. The [text extractor](#translation-worklist) supersedes the early pointer estimates. [AGENTS.md](AGENTS.md) lists the scripts.

```sh
python3.11 tools/feasibility/apply_ips.py      # checks NP, writes build/fd2fsmb-v2.48-np.sfc
python3.11 tools/feasibility/srm_matrix.py     # boot from four save RAM states in Mesen
python3.11 tools/feasibility/core_matrix.py    # run installed libretro cores headlessly
python3.11 tools/feasibility/decode_notes.py   # UTF-8 copy of the author's notes in build/notes-utf8/
```

The upgrade patch is a separate local input. If `build/` is cleared, restore `build/shirento1.1.ips` from the [wiki link](https://www.mediafire.com/file/yvg8u0kf2k5lo4u/shirento1.1.ips/file), supply its path with `--upgrade`, or provide a direct NP dump in `roms/`. The tools never download ROMs.

The Mesen runner checks a sample of the loaded SRAM at frame 1, defaults to random seed 42 and retains logs and screenshots under `build/mesen-*/`. Review the screenshots for progress. PC sampling alone cannot rule out a hang.

## Credits

- FD2FSMB by the author of the blog "6 - 912 = -906". The hack incorporates Min's `shiren_trap_0.2.ips` and `shiren_tsukikage.ips`, with graphics by わらべ and 1054-s.
- English translation by Aeon Genesis, with later fixes on the `aeon-genesis-fixes` branch.
- Disassembly by CelestialAmber, built with DiztinGUIsh, drawing on notes by oyasen20 and fuurai-no-ffff.
