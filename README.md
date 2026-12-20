# Shiren FD2FSMB — English translation

An English translation of **FD2FSMB** ("Fushigi no Dungeon 2 – Fuurai no Shiren – Mild Balance"), a Japanese ROM hack of the Super Famicom game *Fushigi no Dungeon 2: Fuurai no Shiren*.

**Status (2026-12-20)** — The user confirmed that both [Japanese v2.48](#console-test) and the [English pilot](#english-console-check) passed their tests on SNES with FXPak Pro. [Step 9](#roadmap) is underway. The separate development build adds [six-letter names and rankings](#names-and-rankings) and [English inventory and menu text](#inventory-and-other-menus), including [Blank Scroll spells](#blank-scrolls), [equipment seals](#equipment-seals), [bestiary and ranking details](#bestiary-and-ranking-details), [dungeon messages](#combat-and-dungeon-messages), [run history and dungeon selection](#run-history-and-dungeon-selection) and [Valley Inn dialogue and signs](#valley-inn-dialogue-and-signs). It also covers [Bamboo Village and companions](#bamboo-village-and-companions), [Summit Town](#summit-town), [Boulder Valley and Cave River Town](#boulder-valley-and-cave-river-town) and [the Land of the Sun and story captions](#land-of-the-sun-and-story-captions). The [puzzle and editor prompts](#puzzle-and-editor-prompts) complete the current scan of the indexed text. The [opening graphics and title screen](#opening-graphics-and-title-screen), [staff credits](#staff-credits) and [all 49 illustrated area cards](#additional-area-cards) are in English. Fei's puzzle 100 displays all three digits on the title card and status bar. The [font and command audit](#font-and-command-audit) covers the journal clear badges and 54 bitmap slots. The [item and trade replay](#item-names-shops-and-warehouses) checks six-letter item names, payments, warehouse storage and ten storefront icons. Development tests so far are emulator-only.

The Japanese baseline is `build/fd2fsmb-v2.48-np.sfc`, built from verified Japan Rev 1 (NP). The old build used the wrong revision and has been renamed `fd2fsmb-v2.48.sfc.invalid`. See [the trace](#the-first-boot-crash).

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

The Japanese baseline and English pilot run on the user's FXPak Pro. A full English playthrough is still required before release. The two Japanese releases differ at 312,512 byte positions. Keep the original Japanese ROM as the reference for the English disassembly. Check code locations and text IDs against NP before porting anything.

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
| `tools/build_english.py`, `text/pilot.json` | English engine port and sample translations. The builder reads the verified local English reference. |
| `tools/name_patch.py`, `tools/names.asm`, `tools/test_names.py` | Development build hooks and Mesen tests for player names and rankings. |
| `tools/items.py`, `text/items.tsv`, `text/seals.json`, `text/menus.json` | Item names, description layout, equipment effects and menu translations for the development build. |
| `tools/bestiary.py`, `text/bestiary.tsv`, `text/records.json` | Monster families, shared character names, areas and record text. |
| `text/dungeon.json`, `tools/test_dungeon.py` | Combat, traps, monster abilities, status messages and Mesen replays. |
| `tools/journal.py`, `text/journal.json`, `text/ranks.tsv`, `text/choices.json` | Journal labels, rank titles, history counters and choice grids. |
| `tools/test_journal.py` | Mesen tests for the diary, clear badges, transformed stats and 47 menu windows. |
| `tools/town.py`, `text/town.json`, `text/bamboo.json`, `tools/test_town.py` | Dialogue wrapping, sign placement and Mesen tests for Valley Inn, Bamboo Village and companions. |
| `text/summit.json`, `tools/test_summit.py` | Summit Town, Gaibara and the restaurant story, with Mesen replays. |
| `text/valley.json`, `tools/test_river.py` | Roadside encounters, Surala, couriers, Boulder Valley and Cave River Town. |
| `text/story.json`, `tools/test_story.py` | Main story captions, the Golden City inscriptions, staff roll and area cards. |
| `tools/area_titles.py` | Lettering and layout for the hack's 21 additional area cards, using names from `text/records.json`. |
| `tools/floors.asm` | Three-digit support for Fei's puzzle 100 in the title and status bar. |
| `tools/opening.py` | English copyright screen, four opening cards and title logo. The story replay checks the idle boot sequence. |
| `tools/staff.py` | Staff roll, attribution and final card. The story replay checks all rows and the end marker. |
| `tools/test_prompts.py` | Fei’s puzzle prompt, the trap editor, signed number entry and bitmap labels. |
| `tools/storefronts.py`, `tools/test_trade.py` | Town curtain icons and Mesen replays for item names, shopping and warehouse trades. |
| `tools/test_bestiary.py` | Mesen replays for all bestiary pages, Sound test, rankings and weapon and shield icons. |
| `tools/test_seals.py` | Check every named seal in full equipment windows, equip a +25 sword and remove a shield seal in Mesen. |
| `text/spells.tsv`, `tools/test_spells.py` | Blank Scroll spellings, lookup tests and a dungeon save and resume replay. |
| `tools/test_descriptions.py` | Render every nonblank plain item description in Mesen. |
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
| English pilot for step 8 | `6bde9c1a439dff48b5ad7dfff90e8633dc914ee5` | 6,291,456 |
| Step 9 development build with Bamboo Village and companions | `8d54a93870913079f9063ef9d32891534bf458ce` | 6,291,456 |
| Step 9 development build with Summit Town | `88c254902082b0f7965c09e004df02fafe2ac9c6` | 6,291,456 |
| Step 9 development build with Boulder Valley and Cave River Town | `fef82ba732135e7fae2f3c7c50f889b5fb8f89d7` | 6,291,456 |
| Step 9 development build with the Land of the Sun and story captions | `9b28d4ae8bfa6a24419ee82557200b8f862e92e6` | 6,291,456 |
| Step 9 development build with puzzle and editor prompts | `3759d4b705ea2b22363ac95906b2128d21e086fc` | 6,291,456 |
| Step 9 development build with opening graphics and title screen | `b3e84dd21d2f71ed6ed315fe709346fecb2ae620` | 6,291,456 |
| Step 9 development build with staff credits | `f3351ec1b67989b8b1a263b6fc8e6ead62f81d31` | 6,291,456 |
| Step 9 development build with dungeon cards and puzzle 100 | `21f0927ad3934d1b10cc9284f7e52eae5118e180` | 6,291,456 |
| Step 9 development build with all 49 area cards | `021688b1e3e49a435adff3b2dae57ae14b86a72c` | 6,291,456 |
| Step 9 development build with No-Pickup badge and Store label | `b05aa6edbdd1c969ec994ddc0f239829319f5a42` | 6,291,456 |
| Step 9 development build with storefront icons | `da40e440d4592e4d1ce9a71814c7ce88022f7ced` | 6,291,456 |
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

Banks not listed are untouched by both, apart from 11 stray bytes the hack changes in `DF`, `F4` and `FB`. The English source includes opening and staff graphics in `D9` and area-title graphics in `DB`. Neither bank has any offsets changed by both patches relative to their own bases. In `DC`, 2,672 changes overlap at file offsets `0x1C699E–0x1C79D6`, where the hack vacated the Japanese font tables. In `FA`, 298 overlap at `0x3A8D00–0x3A8F37`, including command graphics. Command ID 6 now points to Other where the reference used Quit. Keep the hack's pointer and behavior.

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

The stock lookup uses a starting bank and an ordered threshold list. The English pilot uses that same mechanism across three banks. Treat blank expansion ranges as version-specific and check them against the author's allocation notes.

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
| Glyph review | 2 | IDs 3243 and 3358 intentionally use glyph `046A` for the [scrambled dungeon name](#run-history-and-dungeon-selection). Preserve the four symbols. |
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

All 6,291,456 bytes matched the verified Japanese image, SHA-1 `4dcf8311319a380f0e90b86baa80d88be7b4ac7b`. A mismatch stops the build before replacing `build/fd2fsmb-v2.48-roundtrip.sfc`. A previous successful output may still exist after a failure. This command is specifically for the Japanese baseline. The English pilot has its own encoding, layout checks and output path.

The rebuilt image passed all 16 boot cases and the Mesen dungeon suspend and resume replay. All 20 text regions and all 48 RetroArch core screenshots matched the Japanese baseline.

## English pilot

The local test image is `build/fd2fsmb-v2.48-english-pilot.sfc`. Keep its filename distinct from the Japanese game and start with fresh SRAM. This is a sample for the console gate. The opening, the default name シレン and much of the game remain Japanese.

With the [Japanese source](#japanese-round-trip) generated and the English reference ROM in `roms/`, run these commands.

```sh
python3.11 tools/build_english.py
python3.11 -m unittest discover -s tools/tests
python3.11 tools/test.py build/fd2fsmb-v2.48-english-pilot.sfc --cores
```

- The pilot uses 43 sample entries in `text/pilot.json`, five keyboard entries and nine monster names from the English reference. It reads back all 4,096 entries, checks substitutions and final line breaks on pilot edits, and updates the mirrored ExHiROM checksum at file offset `0x40FFDC`. The current checksum is `3F37`.
- Latin glyphs use the reference's single-byte encoding, bitmaps, dimensions and three-pixel space. The active renderer still reads the hack's extended tables. Displaced Japanese glyphs use new slots starting at index `0480` via `F4`. Latin bitmaps start at file offset `0x1CED00`. The two sample banners use the original title decompressor with re-encoded English cells at `0x1C699E`. The port keeps the NP save writer and its four-character player name. Existing saves, Blank Scroll spellings, ranking behavior, other graphics and longer names need separate testing.
- The three routines at CPU addresses `$C4:B99F`, `$C4:C0ED` and `$C4:C15E` now read pointers at `$5B:0000` and thresholds at `$5B:2000`. The 140,603-byte payload starts at `$5B:2010` and switches banks at IDs 1838 and 2604. The original Japanese table remains in place. The author groups this expansion area with enemy graphics. The builder checks that the entire destination is zero-filled on this exact v2.48 image. Later enemy graphics and future hack revisions need checking before release.
- The English image passed all 16 boot cases. The Mesen replay matched 26 reviewed screen regions and checked 156 live lookups across 86 IDs in all three banks. It entered ACE, resumed the same first floor, picked up a scroll and 17 arrows, inspected the inventory and opened the bestiary. The Japanese replay still passes independently. The test runner selects the corresponding reference based on the active pointer table.

### Names and rankings

The step 9 development build defaults to **Shiren** (ID 449) and accepts up to six letters. The console-tested pilot still uses four letters and its automated run enters **ACE**. Keep both files for the save compatibility check. After the pilot build, run the following from the project root with WLA-DX installed.

```sh
python3.11 tools/build_english.py --dev
python3.11 tools/test.py build/fd2fsmb-v2.48-english-dev.sfc --cores --menus
python3.11 tools/test_names.py
python3.11 tools/test_descriptions.py
python3.11 tools/test_spells.py
python3.11 tools/test_seals.py
python3.11 tools/test_bestiary.py
python3.11 tools/test_dungeon.py
python3.11 tools/test_journal.py
python3.11 tools/test_town.py
python3.11 tools/test_summit.py
python3.11 tools/test_river.py
python3.11 tools/test_story.py
python3.11 tools/test_trade.py
python3.11 tools/test_prompts.py
```

The development build passed the 16 boot cases. The Mesen replay verified the default name on the keyboard and journal, dungeon suspension, a new process and the restored floor. The 124,713-byte development text payload switches banks at IDs 1908 and 3952. The assembly occupies CPU addresses `$57:8000–84B7` (ROM file offsets `0x578000–0x5784B7`) after the author's item tables. The installer checks for zeroes there and checks the original bytes at each hook.

| Layout | Save RAM | Ranking storage | Extra name data at three bytes per slot |
|---|---:|---:|---:|
| English fixes at `332fcab` | 32 KiB | 4 × 50 slots | 600 bytes |
| FD2FSMB v2.48 development build | 64 KiB | 10 × 20 slots | 600 bytes |

The v2.48 table at ROM file offset `0x4AE200` identifies ten blocks starting at CPU address `$B3:6006`. Each has one count byte and twenty 40-byte records. The insertion code at file offset `0x063020` advances by 40 bytes and stops after slot 20. Several dungeon IDs share a block (file offset `0x4D6700`). A fresh save has 15, 1, 5 and 1 seeded entries in the first four blocks and six empty blocks.

The old English table at CPU addresses `$B1:7EF0–7F85` overlaps playtime, the ranking version and gameplay flags. The author's notes mark `$B7` free, but the boot routine at `$46:0000` fills its entire SRAM window with `FF`. Bank `$B6` is initialized separately at `$46:0080` when the save version changes.

On Japanese v2.48 and the pilot the [optional Mesen probe](#automated-tests) found that 768 bytes at CPU addresses `$B6:6100–63FF` survived a restart and dungeon resume. The development build uses part of that space. The probe refuses to run on it.

| CPU addresses | Save file offsets | Development build use |
|---|---|---|
| `$B6:6100–6357` | `0xC100–0xC357` | 200 rows of letters 5 and 6 plus a flag. `01` selects a player, `80–95` select preset names in ROM, and `FF` keeps four letters. |
| `$B6:6358–6359` | `0xC358–0xC359` | Ranking format marker. Clearing rankings invalidates it. The next display or insertion recognizes presets by position, name prefix and score. |
| `$B6:6360–6367` | `0xC360–0xC367` | Six-byte journal name and format marker. The game uses the suffix only when the marker and four-byte prefix match. |
| `$B6:6370–6375` | `0xC370–0xC375` | Temporary player name for drawing a ranking list or detail screen. |

The native journal reader and writer at `$C3:E782` and `$C3:E794` retain the four-byte prefix, the full `VALID` signature and the original checksum. The name extension has a separate marker. The native 40-byte score records and checksum stay in bank `$B3`. The extension moves the matching three-byte rows when the game inserts a score.

The Mesen name suite checks all 22 preset flags, a six-letter custom name, ranking display and erasure. It loads an ACE journal from the pilot, renames it to ABCDEF and checks the same suspended dungeon after a restart. In a separate controller-only test it resumes an adventure, waits for an enemy to defeat ABCDEF and verifies the red name in 16th place and the stored record. A disposable test ROM supplies synthetic scores to the native insertion routine at `$C6:301E` for all ten blocks, a tie, last-place insertion, rejection and eviction. The runner reopens the resulting save with the unmodified development build.

These checks do not establish compatibility with arbitrary Japanese or older saves. Test best times, version changes, later dungeons and hardware persistence before release. The [ranking detail tests](#bestiary-and-ranking-details) cover a selection of the records.

### Run history and dungeon selection

**Run history** on the journal menu shows nine statistics. The author's notes in `冒険の履歴.txt` distinguish the current Wanderer score from the cumulative counters. Dungeon clears exclude Fei's puzzles. The puzzle counter includes repeat solves. Floors reached also counts visits to towns. The history heading and counters use IDs 3505–3514, called from ID 3504. The translation keeps the original events and number formats, including the two ten-digit Gitan fields.

The journal rank combines one of 97 prefixes with one of 25 titles. CPU routine `$49:B800` adds separate indices to text IDs 3584 and 3776. The legendary prefix is at ID 3839. [Rank names](text/ranks.tsv) use a starting ID followed by consecutive entries. The builder leaves the intervening blank slots alone, adds a space after the prefix and checks the longest combination against the 192-pixel row. The translation adds no save fields.

[Journal and menu text](text/journal.json) and [debug item labels](text/choices.json) use the native window descriptors at CPU `$4B:F800` (ROM file offset `0x4BF800`). Each 13-byte descriptor pairs a dialogue key with a menu text ID, dimensions and cursor settings. The builder positions the columns with the installed font. Fei's two grids use different events for their completion marks and count down each column. The practice grid has a separate event for 91F. The four scrambled symbols on the special dungeon screen are intentional. The author's `ダンジョン.txt` describes this dungeon as scrambling numbers including HP and damage. Mesen shows the four symbols at ID 3243, matching the standalone name at ID 3358.

Run `python3.11 tools/test_journal.py` for 55 reviewed regions in `build/journal-*/screens/`.

- The replay opens Run history on a fresh suspended adventure, then supplies large example counters and a long rank on a private save. It also opens Debug settings and Difficulty.
- A display test forces the transformed and 10K Road branches. **Skill** and **Back** fit beside **Map** and **Other**. The test checks 4,660 steps, 123 attack and 234 defense.
- For the 47 choice windows, the replay substitutes a dialogue key at CPU `$C3:EDF7` when opening **Other**. The game draws each native window with its own cursor. The test supplies a mixture of completed and incomplete flags, checks the text pointers and cancels each menu. This verifies layout, including both pages of Fei's puzzles, town services and the abbreviated debug grids. Individual destinations, transaction outcomes and story prerequisites still need normal gameplay coverage.

### Valley Inn dialogue and signs

[The town script](text/town.json) adds 95 dialogue and message entries and 25 signs. These include the barkeep and his daughter, the pot expert, the warehouse guard, Fei, the travelers who teach the controls and a selection of conversations after reaching the Land of the Sun. The pilot already supplies the entrance sign and Mugura's question and **Yes** reply. The guest who points you to the barkeep uses ID 3248 in v2.48. Leave the event at the old ID 1673 intact.

[The layout code](tools/town.py) wraps words at 210 pixels, reserves 84 pixels for a six-letter name and 128 for an item, and centers signs within 224 pixels. Keep at most four lines between clears, including lines added by `{next}`. An earlier version of Sabu's Blank Scroll tip (2236) put the end of the Purify explanation on a fifth line. Mesen showed the next page without that line. The shorter tip and the warehouse guard's trade introduction (3166) now fit. Heiji's examples (2227) use the Katana and Wooden Shield base values of 6 and 3 from the table at ROM file offset `0x0342BD`.

Run `python3.11 tools/test_town.py` for 128 reviewed regions in `build/valley-*/`, including 70 for Valley Inn and 58 for [Bamboo Village and companions](#bamboo-village-and-companions).

- The controller replay answers **No** to Mugura, advances through all five screens, holds **B** toward him to swap places and takes the exit to the dungeon.
- The sign fixture reads the entrance sign repeatedly. It changes the message ID at CPU `$C6:2525` to display every sign from 2340 through 2365. The conversation fixtures use the same hook on Mugura's reply to show the barkeep addressing Shiren, the warehouse explanation, Heiji's equipment lesson, Fei's invitation, Sabu's scroll tip and the trade introduction. The tests check live pointers and rendered text. The fixtures do not exercise those NPCs' story conditions, item transfers or individual maps.

### Bamboo Village and companions

[The next 228 entries](text/bamboo.json) include Bamboo Village residents, shop and Grab Game prompts, the inn and smithy, cart rides, the Food God Shrine entrance and conversations with Oryu, Zato-Kechi and Pekeji. The store clerk's nickname, Sandal-head, returns in his joke about a pair of sandals. His directions use the Drunken Pavilion name from sign 2351.

- Dialogue preserves the timing and sound commands and the original ending of each message. In particular, IDs 1801–1802 end on a clear, 1815–1818 on a pause and 1873 on a wait for more text. The four combinations of Pekeji's questions at IDs 2330–2333 still call the individual options. In the Summit Town build, ID 1874 starts at CPU `$5B:FFE8` and continues in bank `$5C`. The Mesen fixture checks the Rice Ball request and the reply at ID 1875 as well as the four screens of ID 1869.
- Development title records 3 and 4 at ROM file offsets `0x4D581E` and `0x4D5828` use the English reference's Mountain Stream and Bamboo Village graphics. The latter uses the first and last three cells of the longer Bamboo Forest Village banner to match the name in the menus. The pilot retains its two original English banners.
- The Bamboo Village test skips to Mountain Stream 4F by setting the floor index and its mirror to 5 at CPU `$C6:0AB1` in a private Mesen run. It places an adjacent stair, then uses controller input to enter the village from the west, walk into the shop, witness the accident, confirm Shiren's name and speak to Pekeji again. Changing the area ID alone leaves the wrong map state. The test checks both titles, the shopkeeper's lines, the Yes/No prompt, the sibling reveal and the repeated directions to the tavern.
- Other tests substitute messages at Valley Inn to check later scenes, including the charm with Shiren's name, the smith's Goken-Manjikabura explanation and the Plump Man's sunset story. The fixtures check layout and pointer resolution. Later quest progression, payment, recruitment and the full walk from 1F still need gameplay coverage.

### Summit Town

[These 214 entries](text/summit.json) cover the pottery, Togeya and Gakeppuchi restaurants, Naoki, the fortune teller, other townspeople and their wishes. Development title records 5–7 at ROM file offsets `0x4D5832–0x4D584F` use English graphics for Tenma Pass, Summit Forest and Summit Town.

- Follow the Japanese v2.48 text for Gaibara's Fusion Pot lesson (1721). It includes bracers, pairs of the same kind of staff and combinations of different item types. The Scroll Cave reward (2170) uses `{strvar:01}` for the item and the Food God Shrine reward (2535) uses `{strvar:00}` for the monster in the meat name. Keep the game-supplied names. The unit tests also check that all three dishes match the prices and order in menu 1918, from ordering through tasting.
- Run `python3.11 tools/test_summit.py` for 51 reviewed regions in `build/summit-*/`. The test sets the floor index and its mirror to 7 for Tenma Pass 5F or 13 for Summit Forest 7F. From 7F it places an adjacent stair and uses controller input to enter Summit Town. Separate runs walk to the closed Togeya to speak to Toshio and to Gaibara's workshop to see the failed pot, the apprentice's count and the order to throw Shiren out.
- Two Valley Inn fixtures display the Fusion Pot lesson and handoff, the Way of Traps, the meal's effects, Naoki's fee and the gift of Bufoo's Staff. These check text pointers and layout. Full quest progression, payment and delivery of the rewards still need gameplay coverage.

### Boulder Valley and Cave River Town

[These 112 entries](text/valley.json) cover Surala and her parents, the three courier destinations, roadside encounters, the inn conversation, the two later towns and the Three Trials warning. Surala's mother uses **Lala** throughout, matching actor ID 517. Courier choice 1736 now says **Send item**. The choice table at ROM file offset `0x4BF800` links it to questions 1725, 1732 and 1734. The cart destination question 2148 uses a separate menu.

Run `python3.11 tools/test_river.py` for 49 reviewed regions in `build/river-*/`. The tests run on private saves.

- Two 8F runs force the encounter roll and place the chosen character one tile east, updating both the character coordinates and the map. One sends a Big Rice Ball with the courier to Valley Inn and checks the item name in his acknowledgement. Collection at the warehouse and delivery of a filled pot still need gameplay tests.
- The rescue run chooses **Take along** in Neburi Mine, then places a stair and advances the dungeon index to 7 before using it. The game handles the escort and reunion flags. The replay checks both parents' reactions, event values 3 and 2 at WRAM `$7E:D2A0` and `$7E:D31D`, Surala's thanks and Lala's offer to use the depot. The skipped floors still need a continuous escort playthrough.
- A separate 14F run reaches Boulder Valley before the rescue and talks to Lala. Another takes the stairs from Table Mountain 21F to Cave River Town and reads the White Falls Inn sign. Use dungeon 1 and indices 7 and 12 to reach these entrances. A direct jump to a town can leave the entrance coordinates unset.
- The Valley Inn dialogue fixture checks Yabume's warning, Koppa translating the dog's advice, Mugen Ravine and the woman's decision to travel. It also checks Pekeji's IDs 1884 and 1885. The bank boundary that originally fell inside 1884 has moved.

**Area graphics.** Development title records 1–17 cover Valley Inn through Mugen Ravine. The original space between the old font table and the bitmap could hold only 54 literal 76-byte cells. The development build changes the title decompressor's source bank at CPU `$C5:CD20` from `$DC` to `$5E`. It checks that the destination is empty, copies the native graphics at the same low addresses and installs the English cells starting at ROM file offset `0x5E2000`. The text packer stops before this bank. The pilot retains its original layout. Spirit Cave, Boulder Valley and Cave River Town use eight-pixel strips from the English reference to match the travel menus.

### Land of the Sun and story captions

[The story script](text/story.json) covers 72 entries. These include the Golden City reveal, opening narration, Koppa's introduction, the ending, the six inscriptions and the Waterfall Cave warning. Caption layout reserves space for a six-letter player name. The game draws the text progressively. The prologue stops drawing on a scene change, so even a short line can be cut off if earlier captions take too long. Keep the original cue delays. Check that ID 1599 finishes and that Koppa gets to say “Huh?” at 1616.

Development area records 18–24 add **Genma Trial**, **Dragon Trial**, **Final Trial**, **Land of the Sun**, **Golden City**, **Foot of the Rainbow** and **Waterfall Cave**. The renderer uses one byte per cell, reserving `F0–FF` for layout commands. Records 1–17 use high slots. Records 18–28 keep their original development allocations in the low slots. The [additional area cards](#additional-area-cards) share English cells and use the remaining slots. The trial cards use strips from the English reference arranged to match the journal. The travel label at ID 1259 matches the rainbow card.

Run `python3.11 tools/test_story.py` for 142 reviewed regions in `build/story-*/`. The test checks text pointers, cue order, completion and rendered lettering.

- The opening plays from a normal idle boot. Disposable copies enter the prologue and ending directly with Shiren's name on a private save. The original movie scripts run without input. The test captures the finished subtitles at both display resolutions. IDs 1623 and 1624 have no slots in the movie cue table at ROM file offsets `0x46819–0x4694E`. A separate copy substitutes them for the first two opening captions to check their layout.
- The Land of the Sun run sets the floor index and its mirror to 17 and uses the normal entrance coordinates. It follows Koppa into the Golden City. The test changes the sign marker in work RAM to read all six inscriptions through the city's sign handler. ID 2199 switches from centered lettering back to Koppa's reply.
- Five other runs supply area IDs 36–38 and 41–42 to the banner renderer in Valley Inn. A dialogue fixture displays ID 2200 and checks a restaurant conversation across a bank boundary. ID 1907 starts at CPU `$5B:FFAC` and continues into bank `$5C`. ID 1908 starts at `$5C:0024`. A complete run through the trials, boss and ending still needs gameplay coverage.

### Dungeon title cards and floor numbers

[The builder](tools/build_english.py) composes these four names from columns of the local English graphics, matching text IDs 1261–1264. **Fei's Puzzle** uses letters from the original **Fei's Problem** and **Mountain Stream** cards plus a new lowercase z. Shortening and reordering the other titles leaves room for two digits and a blank column before each name.

| Record | Area ID | Title | Numbers checked in Mesen |
|---|---|---|---|
| 25 | 72 | Fei's Puzzle | 99, 100 |
| 26 | 64 | Final Problem | 10 |
| 27 | 48 | Food God Shrine | 16 |
| 28 | 56 | Scroll Cave | 9, 99 |

The [story replay](tools/test_story.py) enters Fei's puzzles by setting dungeon type 8, floor and mirror at CPU `$C6:0AB1` in private runs. The game reads its own floor records and draws the title and status bar. See `build/story-*/banner72_100/title.png` and `hud.png`. These are separate entries into 99 and 100. Solving the puzzles and returning to town remain gameplay checks. For the other three dungeons, the replay supplies the area and floor to the Valley Inn renderer. It checks the title record, individual digit calls and rendered lettering across the full screen width.

The hack expanded Fei's puzzles to 100 and kept two-digit number routines. The last floor record at ROM file offset `0x06183C` supplies 100 with the number flag set. The title used 10 as the tens digit, leaving a broken number. The status bar showed **/0F**. [Two local helpers](tools/floors.asm) fix these displays in the development build.

- CPU `$C5:CCE8` calls `$C5:F700`. For tens value 10 it draws a zero and a leading one beside the units digit. Other tens go to the original digit routine at `$C5:CDB0`.
- CPU `$80:E9AC` calls `$80:FD00`. For 100 it uses the spare column to the left of the floor field. Other values use the original status renderer. The blanking loop at `$80:DFBC` includes that column on unnumbered floors. The bank `$00` copy stays intact.

### Additional area cards

All 49 area records with artwork now have English graphics in the development build. The English reference ends at empty record 29. FD2FSMB's table at ROM file offset `0x4D5800` extends through record 52. Records 0, 29, 35 and 39 have only layout commands and stay unchanged.

[The lettering tool](tools/area_titles.py) reads the names from [the records menu](text/records.json). It combines words and individual letters from the reference title graphics with hand-drawn glyphs for missing characters. Reusing identical 24×24 cells lets the extra cards fit the native renderer. The first 28 titles retain all 160 of their cells. The 21 new cards use 97 cells, of which 73 need new storage. The complete set uses 233 of 240 indices, leaving seven free. Its literal data occupies ROM file offsets `0x5E2000–0x5E652B`. The builder uses free indices in both halves of the table and checks unused high pointers before writing.

| Record | Area ID | Name | Test floor |
|---|---|---|---|
| 30 | 49 | Fei's Extra | 1 |
| 31 | 57 | Pot Cave | 2 |
| 32 | 65 | 10K Road | 3 |
| 33 | 71 | No-Pickup Cave | 1 |
| 34 | 70 | Demon Cave | 3 |
| 36 | 73 | Golden Room | 98 |
| 37 | 74 | Trial Room | 95 |
| 38 | 75 | Last Room | 99 |
| 40 | 77 | Surala Rescue | 2 |
| 41 | 78 | Match Cave | 2 |
| 42 | 79 | Sealed Room | 10 |
| 43 | 76 | Test Floor | 3 |
| 44 | 80 | Dark Pit | 3 |
| 45 | 81 | Hidden Mine | 2 |
| 46 | 82 | Undying Valley | 1 |
| 47 | 83 | Spirit Stream | 3 |
| 48 | 84 | Still Forest | 2 |
| 49 | 85 | Gold Cliff | 3 |
| 50 | 86 | Cursed Land | 3 |
| 51 | 87 | Food City | 2 |
| 52 | 88 | Mt. Amnesia | 1 |

The [story replay](tools/test_story.py) checks each additional title against a reviewed Mesen capture. For example, `build/story-*/banner75_99/title.png` shows Last Room on floor 99. The tests supply the area and floor at the Valley Inn renderer. They verify the native record selection, digit sequence and full-width lettering. They do not exercise the route to each dungeon or its events.

### Opening graphics and title screen

[The opening installer](tools/opening.py) reads artwork from the verified local English reference. The development build shows the English copyright screen, four illustrated text cards and the **Mysterious Dungeon 2 – Shiren the Wanderer** logo. After the title fades, the FD2FSMB journal retains its rankings, difficulty and debug menus.

- The two copyright pointers at ROM file offset `0x3401D7` select graphics at CPU `$D9:D000` and a 32×32 tilemap at `$D9:E000`. Keep the native loaders. The reference's DMA routines and data at `$FA:8D00` onward overlap the hack's command graphics. The installer uses 3,394 bytes of literal tile data including the dictionary and terminator, plus 1,103 bytes of tilemap data. It checks the destination for unused `FF` bytes. The staff roll occupies the preceding space in bank `D9`.
- The native map format uses flag `0E` for literal tile indices and compressed attributes. Palette values are stored as changes from the preceding row. An uncompressed map looked correct but took longer to load and changed the first dungeon generated by the controller replay. With compressed attributes the tilemap, graphics and transfer routines run at Mesen frames 360, 361 and 363, matching the previous build. The same input again reaches the original pickups.
- The four cards use the reference's tiles at ROM file offset `0x190546` and eight line pointers at `0x046AF3`. Their placement lists at `0x04C600` cover 53 cells. At CPU `$C4:4B61` the English branch skips a pronunciation guide that otherwise leaves a stray mark on the fourth card. The logo uses tiles at `0x194546` and a sprite list updated from `0x046989` through the terminator at `0x046A0D`.
- The [story replay](tools/test_story.py) waits without input through the copyright, cards, five captions, title and journal. See `build/story-*/opening/`. Mesen screenshots of the copyright, all four cards and the finished logo matched the reference at frames 420, 800, 1100, 1460, 1700 and 4200. The journal is checked at frame 5400. The logo also displayed in bsnes, bsnes 2014 Accuracy and Snes9x at frame 4200 with seeded random save RAM.

### Staff credits

[The credits installer](tools/staff.py) uses the local English reference for the heading, 26 staff entries and the Chunsoft and Aeon Genesis attribution. It preserves the reference's initials and spellings. Both source rolls end with 完. The development build displays **The End** in the same silver palette, centered over the sunset. It doubles the credits font to keep the original four-row height.

- The 512 two-bit tiles start at ROM file offset `0x196DCA`. At `0x198DCA`, 169 little-endian pointers into CPU bank `$D9` precede a `FFFF` end marker. Each row has a starting column, a 16-bit count and that many tilemap words. The native scroll code stays in place.
- The English rows occupy CPU `$D9:C000–CF7E`. Four new rows at `$D9:CF7F–CFFA` replace pointers 155–158 and leave five bytes before the copyright tiles. The Japanese row data and the hack's nearby edits remain intact.
- The ending replay follows the native scroll through row 168 and the end marker at Mesen frame 22564. Review `build/story-*/ending/staff1.png` through `staff13.png` for the full sequence. The replay captures each screen three frames after a chosen row upload. The display can shift one pixel vertically between runs. The test aligns the first line within that margin before comparing all lettering across the full width. The final capture at frame 22567 shows **The End**.

### Puzzle and editor prompts

The 4,096-entry development text table now passes a check for untranslated literal text outside the original spell table (IDs 1202–1235). Those entries stay in Japanese. The [active Blank Scroll lookup](#blank-scrolls) uses English spellings. The check allows full-width spaces, fixed-width digits at 414 and 417, and the circle and cross symbols at 3409 and 3410. It skips control arguments and icon descriptions. The [font and command audit](#font-and-command-audit) checks the symbols and generated text exercised by the replays.

Run `python3.11 tools/test_prompts.py` for 20 reviewed regions in `build/prompts-*/screens/`, including 14 [bitmap pages](#font-and-command-audit). Each run uses private saves.

- The dialogue fixture supplies puzzle prompt 2473 and actor index 134 so `{strvar:00}` expands to **Seismologist Fei** (ID 585). It checks the instructions for repeating the last puzzle with **00** and picking one at random with **Cancel**. This checks the wording and layout. The normal v2.48 puzzle choices use the two [numbered grids](#run-history-and-dungeon-selection). The fixture does not establish whether the older prompt is reachable.
- The editor fixture substitutes dialogue key 3265 when opening **Other**. The game reads menu 3264 and expands eleven `FBFF` events, each of which draws a trap name and a range marker. Each name occupies 87 pixels, the marker takes 25 and the gap takes eight. This keeps the second column aligned with the 120-pixel cursor stride. An explicit break before the sixth row keeps **Break trap** in the lower right. The replay moves the cursor to it and cancels. Trap destruction and the effects of changing a trap still need gameplay coverage.
- In the same run, key 2377 opens the signed number editor. It draws IDs 412 and 413 with the English plus and minus glyphs. The replay enters **+11**, changes the sign and confirms that the editor returns the byte `F5` (−11).

### Font and command audit

The [Mesen hooks](tools/tests/glyphs.lua) record the first frame for each font index at CPU `$C4:B882` and each bitmap index at `$C4:A6E9` and `$C4:A768`. The development gameplay and item description tests write these decimal indices to `glyphs.tsv` beside the screenshots. [The runner](tools/test.py) rejects missing font activity and any index outside the reviewed sets. The pilot deliberately mixes languages and is exempt.

- **Journal clear badges.** ID 3083 uses twelve `FDFF` events. The test supplies the eleven clear flags during the draw at CPU `$49:B8C0`, then restores the original bytes. The expected lookups are a spacer, the Condor and IDs 3084–3093. One icon the character list calls reserved, glyph `0436` at ID 3090, actually showed 拾 for No-Pickup Cave. The new **NP** monogram uses the same 17-pixel advance. Only the bitmap at ROM file offset `0x1CE380` changes for this badge. See `history/badges.png` in the journal results.
- **Command bitmaps.** The prompt test reopens the rice ball menu 14 times. At CPU `$C4:9F38` it substitutes four display indices per page and cancels without executing an action. Slots 0–37 include the two disabled kana switches, now both blank. The local English reference retained 倉庫 in slot 25. **Store** fits its three 8-pixel strips at ROM file offset `0x3A864A`. Slots 38–53 include equipment and status symbols, **Sell**, counts 1–10 and a blank. Review `bitmaps/cmd00.png` through `cmd52.png`. This exercises every slot from 0 to 53. Which actions can actually select slot 25 remains unconfirmed.
- **Alternate menus.** Japanese graphics remain in the ROM at file offsets `0x3A8D90`, `0x3A8DC0`, `0x3A8DF0` and `0x3A8E7F`. The dispatch at CPU `$4A:5100` draws indexed text for **Skill** (3074), **Back** (3075) and the alternate trap command **Set** (2530). The journal and dungeon replays check those paths.

The development build with **Store** passed 43 unit tests, 16 boot cases, 706 rendered region comparisons and 219 item description checks. The 107 Mesen traces recorded 98 distinct font indices and all 54 command slots. Compared with the previous area-card build, 67 bytes changed across the badge and two command graphics, plus four checksum bytes. The save format, ranking data and text pointers are unchanged.

A font index alone cannot detect a wrong English word, a reused Latin slot or lettering drawn by a separate tile loader. Keep reviewing screenshots and adding gameplay paths.

### Item names, shops and warehouses

Run `python3.11 tools/test_trade.py` for 47 reviewed regions in `build/trade-*/screens/`. The [controller replay](tools/tests/gameplay.lua) uses private Mesen saves. The tests check the rendered text, live pointers and the results of each transaction.

- **Name an item.** The fixture substitutes a Clumsiness Bracer (158) for the starting Big Rice Ball at CPU `$C3:0295`. Shiren sees a yellow **Platinum Bracer**. Choose **Name**, type **ABCDEF**, suspend on 1F and resume in a second process. The game regenerates the starting item, so the same hook supplies the bracer type again. The green **Bracer:ABCDEF** matches pixel for pixel after resume. The equip message and equipped entry also show the name. Only the game writes the name and identification flags.
- **Buy and sell.** Follow the [Bamboo Village shortcut](#bamboo-village-and-companions) through Pekeji's scene. Take a Big Rice Ball, try to pay with zero Gitan and check that it remains unpaid. The fixture then supplies 1,000 Gitan at WRAM `$7E:893F`. Paying 200 leaves 800. Putting down a rice ball and accepting the shopkeeper's offer of 50 leaves 850. The test checks the stock flag at each step.
- **Trade and store.** Ask the Valley Inn guard for a Club before registering it (3162), after setting the registration bit at WRAM `$7E:D500` with zero points (3163), then with three points at `$7E:D520` (3164). The game charges one point and gives Shiren a Club. Put it on the warehouse floor, leave the building, re-enter and retrieve it. The test checks coordinates, points, bag contents and matching Club labels. Storage across adventures and collection of courier deliveries still need tests.

**Curtain artwork.** The map loader at CPU `$80:D6F7` reads 32-byte tiles from the shared atlas. Tile 1 starts at ROM file offset `0x20150C`. The [installer](tools/storefronts.py) replaces ten painted characters with pictograms, keeping the blue fabric, circular border and original palettes. The warehouse uses a chest, the inn a bed, the tavern a mug and the rankings a trophy. The other icons show a cart, sword, Gitan bag, steaming bowl, deposit arrow and pot.

The unit test checks all 115 tile lists from the pointer table at ROM file offset `0x200000`. Each map set that loads a design includes all four cells. The replay checks the warehouse and inn in place and previews the other eight designs in those same two doorways using temporary ROM copies. Their native locations still need visual review.

The storefront build passed 44 unit tests, 16 boot cases, 753 rendered region comparisons, 219 item descriptions and 229 spell inputs. Compared with the **Store** build, 1,004 bytes changed in the atlas plus four checksum bytes. Restoring the original 40 tiles and recalculating the checksum reproduces the previous build byte for byte. The game code, text and save layout are unchanged.

### Inventory and Other menus

In the development build, text IDs 764–993 hold item names. Add 595 to get the corresponding plain description ID. The 219 rows in `text/items.tsv` include seven entries the author marked as in development. The other eleven description slots are blank in v2.48 and remain byte-identical. Some items that were placeholders in the older English game have new effects in this hack. Use the Japanese v2.48 text for those. The builder wraps descriptions at 210 pixels using the installed font and rejects a fourth line.

The development build also translates unidentified item names, 110 seal effects and a selection of item messages. Short English names in brackets identify the seals in both Info and the Unseal Scroll menu. All 38 command bitmaps use the hack's existing command indices, including **Other** at index 6. The item action window is five tiles wide so **Remove** fits (width at ROM file offset `0x049D3E`).

- The Mesen `--menus` replay checks 42 screen regions using controller input. It opens actions and descriptions for a Big Rice Ball, a Powerup Scroll and Wood Arrows, equips and removes the arrows, visits **Status**, **Floor**, **Combos** and **Dungeon**, checks the first item guide page and opens the **Give Up** confirmation.
- `tools/test_descriptions.py` reuses the Info window on a private save and substitutes the nested name and description IDs. All 219 pairs rendered with the expected row counts and no overflow. The screenshots are in `build/descriptions-*/`. This checks layout only. The [seal tests](#equipment-seals) exercise the separate equipment windows. Individual item behavior still needs gameplay coverage.
- The [puzzle and editor replays](#puzzle-and-editor-prompts) cover the last prompts identified by the text scan.

### Bestiary and ranking details

**Other → Bestiary** has 433 named entries across four levels. The [family table](text/bestiary.tsv) uses hexadecimal row numbers. Rows `01–3B` and `CA–D9` have four names each, including item categories and the author's placeholder labels. The middle 133 rows (`3C–C0`) share one set of names across all levels. Most come from the local English reference. ID 527 is a second Shopkeeper in v2.48. Rows `C1–C9` remain blank at each level. New monster names are English localization choices based on the Japanese hack. The bestiary permits 128 pixels, but each name must also fit the [99-pixel combat limit](#combat-and-dungeon-messages). The level-three Keyaki entry at ID 2905 shares its final **ki** and terminator with ID 2906.

[Record text](text/records.json) includes places, defeat and victory messages, ranking labels, blessings and clear records. The renderer places some figures and names on fixed tiles. Preserve the spacing commands on IDs 1270, 1273, 1275, 1278, 1301 and 1309. Removing padding can clip player names or the fullness percentage even when a label looks short enough. ID 3465 starts two bytes into the difficulty prompt at ID 3464.

`tools/test_bestiary.py` checks 62 rendered regions in Mesen and verifies the live text pointers. Screenshots go to `build/bestiary-*/screens/`.

- Controller input visits 49 list screens, checks every row in order, opens Gitan Mamul's stats, toggles **Attack** to **Special** and wraps **Sound test** from 000 to 999.
- The ranking replay opens the first six preset records, including one with 140% maximum fullness. Two additional views temporarily substitute equipment flags when the renderer reads work RAM. They check both icons on both equipment rows. The native routines at CPU addresses `$4F:0300` and `$4F:0320` draw tiles `$27CE` and `$27CC` for bits `$80` and `$40` respectively. The test restores each byte immediately after the read.
- The replay covers names and layout. Monster abilities in combat, other defeat and clear conditions, blessings and best-time screens still need gameplay tests.

### Combat and dungeon messages

[Dungeon text](text/dungeon.json) supplies 428 entries, including attacks, monster abilities, status changes, item effects, hunger warnings, Monster Houses, traps, control hints and companion messages. The 24 jokes use English wordplay. The pilot, menu and dungeon translations together cover every literal string in IDs 0–363. Control-only entries, the empty ID 183 and the separate data after it stay intact.

The game can queue several calls at CPU address `$C6:2525` on a single turn. ID 32 names the attacker and ID 8 reports damage taken. ID 44 names both combatants and ID 9 reports damage dealt. The two-line box pauses for input if the first message takes both lines. Keep ID 44 on one line. Two 99-pixel names plus 24 pixels of English text use 222 of the 224 available pixels. ID 61 takes the defeated name from variable `87` and ID 7 gives EXP.

The 30 trap names at IDs 2784–2814 also supply the modification rows at IDs 3280–3310. The builder pads each name to 87 pixels before event `FAFF`. IDs 2787 and 3283 stay blank. The three-tile command at index 33 reads **Step** in **Trap → Step / Ignore**.

`tools/test_dungeon.py` checks live text pointers, message order, arguments and 15 rendered regions. The screenshots are under `build/dungeon-*/screens/`.

- In one controller-only run Shiren takes a hit from a Kid Tengu, fights back and gains EXP. In another he dodges an attack and eventually falls. A separate width test substitutes two 99-pixel display names in the same fight.
- Two private item fixtures supply a five-use Trap Pot or a Sleep Herb in the starting slot. The game selects an Unequip Trap, handles stepping on it with no gear, and processes sleep and recovery in the other run.
- The alternate trap test temporarily supplies mode 1 when the game reads work RAM at CPU `$7E:D52E`. It checks **Set / Ignore** and stops before selecting an action. The normal trap run still checks **Step / Ignore** and the result.
- Other monster abilities, trap modifications, unusual item combinations and the jokes still need in-game review. The screen checks cover representative sequences.

### Equipment seals

FD2FSMB v2.48 supports **up to eight seal slots** per item. The older English game's 12-seal test uses a different layout. CPU code at `$C4:A019` reads the eight seal numbers from work RAM starting at `$7E:8F0C` plus the item slot, with a stride of `0x80`. Bit `0x20` at `$7E:8C0C` plus the same slot marks fused equipment. The Info header shows **Seals (built-in + added) / capacity**. Weapons and shields also show the base stat, upgrade limit and growth.

| Equipment | Description table (ROM file offset) | Named seals |
|---|---|---:|
| Weapons | `0x4B0000` | 48 |
| Shields | `0x4B0080` | 42 |
| Bracers | `0x4B0100` | 35 |

The 125 named entries share 110 text IDs in `text/seals.json`. Seal value zero uses empty ID 2946. Weapon slot value 49 points to the line break at ID 2971. Both stay unchanged. Keep each complete label and effect on one line within 210 pixels. The game also inserts that entire line into messages about gaining or losing a seal. Give it a line of its own.

`tools/test_seals.py` uses private Mesen saves. It supplies equipment at item creation and sets the eight slots for each test. The bracer fixture marks its type identified in the temporary save. Tests compare the actual item and seal lookups and 23 reviewed screen regions. The 17 full Info windows cover all named entries. Two further controller sequences equip a **Hiken Kaburasutegi+25** and use an **Unseal Scroll** on a Divine Shield. Removing the last seal must leave the first seven in order, with an empty last slot and the updated count in Info. These fixtures cover display and removal. Natural fusion, individual combat effects and console behavior still need separate checks.

### Blank Scrolls

Choose **Scribe** on a Blank Scroll and enter the spell shown in the desired item's **Info** window. For example, enter **Light** to reveal the map or **Slash** for Airslash. Capitalization is optional. You can write only once. [The spell list](text/spells.tsv) uses item name IDs and contains 35 effects plus five alternate spellings for Monster House. The first spelling in each row supplies the in-game hint.

FD2FSMB moved the active spell table. CPU routine `$C3:091F` searches IDs 2624–2660 and returns `$56 + (ID - 2624)`. The Blank Scroll and reserved slots keep their line breaks. IDs 2662–2666 all resolve to Monster House. The two ground checks for Haven now use ID 2650 in place of the old ID 1228. The two for Time Bomb already use 2649. The old retail spell table can stay in Japanese. Compare the author's `白紙の巻物.txt` in the decoded notes.

At CPU address `$C4:C0E0` the comparator folds the English font's lowercase letters to uppercase and checks the full spelling through its terminator. The six-letter editor, item storage, save format and effect dispatch stay as in v2.48. The older English disassembly uses eight letters. Avoid porting those extra bytes into this hack. Use a separate save for development. Previously written Japanese spellings are unsupported.

The Mesen spell suite sends 229 inputs through the original lookup routine and all four ground checks in a disposable ROM copy. A gameplay test supplies an unwritten Blank Scroll when the game creates the starting Big Rice Ball. On resume the game regenerates the floor and replays saved actions, so the test supplies the same starting item each time. Controller input writes **LIGHT**, suspends the run, reopens it in a new process and reads the scroll. The test checks the saved spelling, effect `$58`, reveal message and map. Separate runs check the messages for an unwritten scroll and the invalid six-letter spell **ABCDEF**. The other effects still need individual gameplay coverage.

### English console check

**Passed on the user's SNES with FXPak Pro on 2026-12-19.** The user completed the full pilot checklist, including Latin name entry, village dialogue, dungeon suspension, a power cycle, resuming the adventure, the bestiary and item pickups. They reported that the menus and pickups looked good and reported no save or display problems.

The user also saw Japanese in deeper **Other** menus, item actions and item descriptions. This matches the pilot's scope. The sample in `text/pilot.json` covers the **Other** menu labels (ID 3392), the pickup message (ID 28) and selected item names (IDs 780, 861 and 939). The [development build](#inventory-and-other-menus) expands this coverage. This console run used **ACE**. Include six-letter names and rankings in the next essential hardware milestone.

To repeat the test, use the pilot filename above, leave the difficulty at Normal and keep existing saves separate.

1. Choose **New journal → New game**. Use the Latin keyboard to enter **ACE** and choose **Done**. Check the Valley Inn banner, the village sign and Mugura's question about swapping places.
2. Enter Old Cedar-lined Road. Before taking a turn on 1F, open **Other → Suspend**. Wait for the power-off message and allow the cart to save. Power off and on, select **Play → Continue adventure**, and check the name, floor, position and inventory.
3. Check **Other → Bestiary** for Mamul, the other monster names and the directions. Check **Tools** for Big Rice Ball. Pick up an item and inspect the pickup message and inventory. Floor layouts and drops may differ from the emulator. A Powerup Scroll or a stack of Wood Arrows will show the complete sample message in English.
4. Report any missing or clipped text, wrong actions, crashes or save trouble with the screen and action that triggered it.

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

**Passed on the user's SNES with FXPak Pro.** The user entered a dungeon and confirmed that a post-death save loaded after a full power cycle. In a second test, the user confirmed that suspending and resuming an active dungeon adventure worked. These results cover the Japanese v2.48 baseline. See the separate [English pilot results](#english-console-check).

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
python3.11 tools/test.py --gameplay-only --probe-ranking-sram
python3.11 tools/test.py build/fd2fsmb-v2.48-english-pilot.sfc --gameplay-only --probe-ranking-sram
```

The optional `--probe-ranking-sram` check marks two ranges in a private copy of the suspended save between Mesen processes. It verifies the [seeded ranking counts](#names-and-rankings), the version in bank `$B6`, persistence of the 768-byte marker in `$B6` and clearing of the matching marker in `$B7`. Default runs resume the unchanged save.

The Japanese v2.48 replay passed in Mesen 2.2.1. It uses controller input and starts with a private 64 KiB save filled with `FF`. The separate boot tests use all four [initial states](#boot-test-results). Each Mesen boot must return from the seed routine, run 3,000 frames and produce different screenshots at four checkpoints.

1. Create a diary, accept the default name, open the village menu and check the empty inventory message. Read the sign, talk to the villager, answer the question and walk into the dungeon.
2. On the first turn of 1F, select **Other → Suspend Adventure**. Start a new Mesen process with the resulting save and select **Continue Adventure**. Compare area, floor, coordinates, HP, hunger, 20 item counts and the floor layout, then reopen the menu. This route starts with no items. Equipment, seals, rankings and later floors still need separate scenarios.
3. Throughout both runs, check the order of key messages and compare each observed text pointer with the ROM table and expected bank. The baseline exercised 111 lookups across 67 distinct IDs. An automatic line wrap or page overflow fails this route. The Lua hooks and timing are specific to v2.48 and will need checking when porting the English engine.

The runner exits with a failure status on a mismatch. It prints the output directory under `build/regression-*/`. Inspect `new/trace.tsv`, `resume/trace.tsv` and their PNGs for the failing frame. The Japanese replay compares bright pixels in 20 regions with reviewed hashes in `tools/tests/japanese-v248.json`. The pilot uses `tools/tests/english-pilot.json` and also checks yellow bestiary names. A passing comparison covers only those regions. Full PNGs remain available for checking alignment, colors and surrounding text. Temporary ROM copies and Mesen saves are removed after each process.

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

1. **Set up the repository.** Done. The initial commit is `87ad574`, ROMs are ignored, and `decode_notes.py` produces the UTF-8 notes.
2. **Build a reproducible baseline.** Done for v2.48. Both the upgrade path from v1.0 and the direct NP path produce the same verified image.
3. **Verify first boot and fix any remaining crash.** Done for v2.48. [All four SRAM states passed](#boot-test-results) on all four tested emulators. The correct revision resolves the crash.
4. **Gate: the hack runs on the console.** Passed for Japanese v2.48. The user confirmed [dungeon entry, save persistence and resuming a suspended adventure](#console-test) on the SNES with FXPak Pro.
5. **Dump the text.** Done for Japanese v2.48. The [translation worklist](#translation-worklist) compares all 4,096 IDs against NP and Japanese v1.0 and links the English reference.
6. **Build the reinserter.** Done. The [Japanese round trip](#japanese-round-trip) reproduces all 6 MiB byte for byte.
7. **Port the English font and text engine.** Done for the [English pilot](#english-pilot).
8. **Gate: English works end to end on the console.** Passed for the pilot. The user completed the [FXPak Pro test](#english-console-check), including a dungeon save and resume after a power cycle.
9. **Translate** the remaining text. [Names and rankings](#names-and-rankings), [inventory and menu text](#inventory-and-other-menus) and [Blank Scroll input](#blank-scrolls) are in the development build. The [equipment seal tests](#equipment-seals) cover the Info and Unseal windows. The [bestiary and ranking details](#bestiary-and-ranking-details) now have a dedicated replay. The [dungeon replay](#combat-and-dungeon-messages) covers attacks, defeat, a trap and sleep. The [journal replay](#run-history-and-dungeon-selection) covers Run history, stats and dungeon selection. The [Valley Inn replay](#valley-inn-dialogue-and-signs) covers the swap tutorial, town signs and selected conversations. The [Bamboo Village replay](#bamboo-village-and-companions) reaches Pekeji in the shop. The [Summit Town replay](#summit-town) reaches Gaibara and Toshio. The [later town replays](#boulder-valley-and-cave-river-town) cover Surala, a courier and both town entrances. The [story replay](#land-of-the-sun-and-story-captions) checks the Land of the Sun, the Golden City, the opening narration and ending captions. The [prompt tests](#puzzle-and-editor-prompts) cover Fei, the trap editor and signed input. The [opening graphics](#opening-graphics-and-title-screen) use native loaders. Keep the copyright tilemap attributes compressed to preserve boot timing. The [staff credits](#staff-credits) end five bytes before the copyright tiles. The [dungeon title cards](#dungeon-title-cards-and-floor-numbers) cover records 25–28. Keep the three-digit checks for Fei's puzzle 100. All [49 illustrated area cards](#additional-area-cards) now use 233 of 240 cell slots. The [font and command audit](#font-and-command-audit) covers the clear badges and menu bitmaps. The [item and trade replay](#item-names-shops-and-warehouses) checks naming, payments, warehouse trades and storefront icons. Next, test filled pots, courier deliveries and warehouse storage across adventures. Expand the Mesen tests as each screen changes.
10. **Gate: full playthrough on the console** before any release, plus a boot-and-save check on each target emulator.

Any hardware-only failure found at any step reopens the question in step 4.

Keep SD card swaps to a minimum. Use Mesen for routine iteration and bundle essential checks of save persistence, rankings and rendering into a console milestone. The final playthrough remains required. Escalate any hardware-accuracy concern as soon as it arises.

## Open questions

- Is v2.48 the latest release of the hack?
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
