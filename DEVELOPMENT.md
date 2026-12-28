# FD2FSMB English development notes

[Project overview](README.md) · [Build instructions](#latest-english-build) · [Automated tests](#automated-tests) · [Roadmap](#roadmap)

## Latest English build

Run `python3.11 tools/build_english.py --dev` with the local [build inputs](#translation-worklist) in place. Open **`build/latest-build/`** for the current development files.

**Apply exactly one IPS** to a clean, headerless 4,194,304-byte Japanese ROM. Match the input CRC32 first because IPS cannot check it. Each patch includes FD2FSMB v2.48 and the English translation. The v1.0 patch includes the revision changes too. Skip all separate upgrade and hack patches.

| Japanese input | CRC32 | Patch in `build/latest-build/` |
|---|---|---|
| Original v1.0 | `AF5703EE` | `fd2fsmb-v2.48-english-dev-from-japan-v1.0.ips` |
| Rev 1 (NP) | `824AA6B5` | `fd2fsmb-v2.48-english-dev-from-japan-rev1-np.ips` |

Both produce the same 6,291,456-byte English ROM. See `README.txt` in the folder for this build’s output CRC32 and input, patch and output hashes. The accompanying `fd2fsmb-v2.48-english-dev.sfc` is ready for local play. Keep it private.

To generate both patches, the builder needs Japanese v1.0 in `roms/` and either a clean NP dump or `build/shirento1.1.ips` (override with `--upgrade PATH`). The game is still built from the verified NP-based hack. The [IPS writer](tools/make_ips.py) compares each clean input directly with the finished English image and checks that applying each patch reproduces every byte. The regression scripts still use the identical `build/fd2fsmb-v2.48-english-dev.sfc`. Running the historical pilot build without `--dev` leaves the latest folder alone. These outputs stay local pending the full FXPak Pro playthrough.

## Step 11 playtest reports

### Cracked bracer label

The December 27 build uses **(Cr)** for a cracked bracer in inventory and Info. The formatter at CPU `$C4:FF45` appends four literal glyphs outside the indexed script. Only their four operands and the header checksum pair differ from the Step 9 image. Save data and the crack and repair rules are unchanged.

The [equipment replay](#equipment-seals) now checks the equipped, fused Bargain Bracer, Drainproof Bracer, an unidentified Aquamarine Bracer and an intact Bargain Bracer. The first draft of this test set the fused flag on a bracer with no seals. The Info routine at CPU `$4E:1080` subtracted the one built-in seal from zero occupied slots. That invalid count produced glyph `$0100`. The corrected test uses the game's item creation routine, verifies the built-in Bargain seal and adds Trapper. Info shows **Seals (1+1)/2**. Keep the glyph guard active.

Both local IPS files reproduced the new image. The 76 unit tests, 16 boot cases, Mesen suspend and resume, menu checks and 28 equipment comparisons passed. The [full Step 9 run](#full-development-regression) applies to the previous image. The full FXPak Pro playthrough remains open.

### Spirit Cave doorway

The December 27 Ares state shows a wall over the eastern exit at (53, 9) on Spirit Cave 13F. The terrain byte at `$7E:A95F + 64*y + x` is `$72` (doorway). At tilemap column 24, row 8, all 16 tile indices in the 4 by 4 block disagree between BG1 and BG2 after masking off palette and priority attributes. One layer contains passage tiles and the other contains a wall.

In Mesen, continuing from a private copy of the battery save restored the same terrain, position, 44/82 HP and 3,761 G in Japanese v2.48 and English. Both layers agreed at the doorway in both builds, including after crossing it in each direction. Copying the mismatched BG2 entries from the Ares state into the corresponding positions reproduced the visual defect in both builds. Walking eight steps west and returning scrolled the bad tiles away. This experiment confirms what was drawn. The original trigger is still unknown. Leave the renderer unchanged pending a replay starting before the first bad frame.

## Step 10 progress

**Step 10 is complete.** The [English FD2FSMB v2.48 wiki](https://joey-astrologo.github.io/Shiren-FD2FSMB-English/) is live on GitHub Pages. All six checkpoints passed. The full FXPak Pro playthrough follows in Step 11.

GitHub Pages serves the root of `gh-pages`. The [first deployment](https://github.com/joey-astrologo/Shiren-FD2FSMB-English/actions/runs/50944427212) published the five files from `docs/` at main commit `b661db3`. The live HTML, stylesheet and both scripts matched the reviewed files byte for byte. Chrome confirmed all 13 chapters, mobile search for Gakeppuchi and the [Katana bookmark](https://joey-astrologo.github.io/Shiren-FD2FSMB-English/#items/Katana).

For later updates, edit `docs/` on `main` and run the [wiki checks](#wiki-sources-and-checks). Changes to `main` alone leave the live site unchanged. To publish an approved update from committed files, run `git subtree push --prefix=docs origin gh-pages` from `main`, then verify the deployment. Keep ROMs, saves and patches outside the site.

- [x] Check the Japanese topic list, author’s changelog and v2.48 tables. Add source credits and distinguish patch corrections from original behavior.
- [x] Draft the dungeon guide and encounter lookup. The ten ranked routes cover 872 floor entries. The guest has 33 choices. Both rescue guides warn about the last bag slot.
- [x] Build the inventory and equipment references. Include 212 items, price adjustments for 93 items, 35 Blank Scroll results, 178 mixed recipes, 125 seals and 34 resonance combinations.
- [x] Draft survival advice for 30 traps, eight special houses and 63 families. The 252 rank entries include repeated names and companions. The meat table lists 234 entries with attack and defense bonuses, sources and prices. The stopped Urchin shares the active family’s entry. This is why the [gameplay tracker](GAMEPLAY.md) and the wiki count families differently.
- [x] Apply the chosen light theme on desktop and mobile. Use the English patch’s storefront icons and omit decorative illustrations.
- [x] Review the content and test the local site. Check that only the five public files are in `docs/` and test bookmarked sections under the repository path offline.

### Wiki sources and checks

The [Japanese wiki](https://w.atwiki.jp/hack_shiren/pages/1.html) credits 6-912 and lists v2.47. Its [dungeon overview](https://w.atwiki.jp/hack_shiren/pages/56.html) labels its table v2.35. The [FAQ](https://w.atwiki.jp/hack_shiren/pages/42.html) links v2.48. The English pages use original explanations, local v2.48 data, the author’s notes and the replays here. For example, the [older Large Mine entry](https://w.atwiki.jp/hack_shiren/pages/37.html) conflicts with the [v2.48 HP checks](#rice-ball-through-large-mine). The arrows article was inaccessible during review. Use the [Bowya and Kid Tank](#bowya-and-kid-tank) and [Bandit](#bandit-arrows) replays. For Pot Cave, No-Pickup Cave and Golden Room, use the local dungeon notes, ranking tests and encounter data.

Open `docs/index.html` directly in a browser. No server or ROM is required to read the generated site. Search with **/** and close search with **Escape**. The [exporter](tools/build_wiki.py) checks the Japanese NP baseline hash and reads the translation tables, [monster notes](text/wiki_monsters.tsv) and [English storefront patterns](tools/storefronts.py). It writes only the public reference data to `docs/data.js`. The original inputs, emulator captures and local experiments stay outside `docs/`.

```sh
python3.11 -B tools/build_wiki.py
python3.11 -B -m unittest discover -s tools/tests
# One-time install for local Chrome checks
python3.11 -m pip install --target build/wiki-browser playwright
PYTHONPATH=build/wiki-browser python3.11 -B tools/check_wiki_browser.py
```

The project passed 76 unit tests including four [IPS checks](tools/tests/test_ips.py) and nine [wiki checks](tools/tests/test_wiki.py). [Chrome checks](tools/check_wiki_browser.py) exercised the navigation, filters, internal links, price searches, two reward warnings and floor lookup at widths of 320, 390, 768 and 1440 pixels. Chrome also reopened bookmarks to a dungeon, a filtered item list and a meat entry using a local simulation of the GitHub Pages path. These checks use emulated viewports. The tables cover regular encounters, base prices and price adjustments. Special spawns and individual shop quotes can vary.

### Dungeon entrances and unlocks

The [guide’s entrance checklist](docs/index.html#routes/@unlock) follows **New game**. The [Japanese FAQ, A5](https://w.atwiki.jp/hack_shiren/pages/42.html) separates the [inn guest](#valley-inn-guest-and-unranked-dungeons) after the Condor rescue from the cart after Final Problem. The [Japanese dungeon overview](https://w.atwiki.jp/hack_shiren/pages/56.html) leaves the 50-puzzle requirement uncertain. The [v2.48 puzzle test](#solving-feis-puzzles) establishes that one solve suffices alongside the three story clears. Both [Naoki](#food-god-shrine-rescue-and-rewards) and [Gaibara](#scroll-cave-rescue-and-rewards) can award the required clears from 16F onward.

The following are CPU addresses in Japanese NP v2.48. The corresponding event checks also match the English development ROM. Event IDs and values below are hexadecimal. These are script checks and dialogue evidence. The two town quests have not been replayed end to end from a fresh journal.

- **Scroll Cave.** Gaibara’s pot search at `$C1:0E35` skips Monster Pot (`BE`) and Todo Pot (`C1`). At `$C1:0DD6` the Fusion Pot scene (1788) advances event `04` to `05`. The Valley Inn check at `$C1:5F28` requires the Condor bit and stage `05` or `06`. The script at `$C1:53D6` advances the event to `06` and places the fourth apprentice. At Summit Town `$C1:5F5B` accepts stages from `06` onward. [Saruyama’s dialogue](text/summit.json) (2159–2164) identifies the scroll and warns that carried items disappear.
- **Food God Shrine.** Naoki’s early checks at `$C1:6170` and `$C1:6217` stop at 3F and 7F respectively. The restaurant checks at `$C1:61AD` and `$C1:61E8` also read Gaibara’s event. Paying the last of 10,000 Gitan (1967) sets event `09` to `06` at `$C1:29C2`. Toshio’s staff handoff (1985) advances it to `07` at `$C1:2E55`. The Bamboo Village check at `$C1:62C3` requires the Condor bit and stage `07` or `08`. The script at `$C1:5489` sets `08` and places the [crowd near the monument](text/bamboo.json) (2173–2179).
- **Gara’s cart.** Boulder Valley and Cave River Town call `$C1:445C` and `$C1:4479` to raise cart event `15` to at least `01` and `05` respectively. Gara’s destination selector at `$C1:4394` jumps to `$49:8400` and tests bit `08` of WRAM `$7E:D2AB`. [Take the stairs beyond Final Problem 99F](#victories-and-defeats) to set it. The [wiki test](tools/tests/test_wiki.py) compares `$49:84C0` with the [English menu](tools/journal.py) in column order. One clear opens all six ranked destinations.
- **Postgame.** The author’s readme describes an alternate journal start. At `$4E:0111` the game initializes events `04/09/14/15/17` to `06/07/02/05/1F`. This satisfies the entrance checks without playing through the quests.

## Step 9 progress

The development build passes the [indexed text scan](#puzzle-and-editor-prompts). The active Blank Scroll system uses English. The [61 illustrated cards](#additional-area-cards), [10 ranked dungeons](#victories-and-defeats) and [33 unranked choices](#unranked-victories-and-completion-marks) have emulator coverage. The victory tests use shortcuts to reach the relevant events.

### Before the English wiki

**Step 9 is complete. All 15 planned batches passed.** The [English wiki](#step-10-progress) is live.

- [x] **[Fei's puzzles](#solving-feis-puzzles).** Solved 1 and 100, checked all three digits during play and confirmed both marks after a restart.
- [x] **Gameplay mapping in Step 9.** All 153 entries in the [gameplay tracker](GAMEPLAY.md) have evidence, covering 30 traps, 64 monster families, 24 pots and 35 scrolls. [Batch 8](#hiding-pot-through-todo-pot) and [batch 9](#gaibara-pot-through-surprise-pot) finished the pots. [Batch 10](#bigpot-through-massacre), [batch 11](#detonate-through-slippery) and [batch 12](#time-bomb-through-introduction-letter) finished the scrolls. [Batch 4](#gyazar-through-kimen-musha), [batch 5](#ghost-musha-through-impasse-dragon), [batch 6](#spinning-polygon-through-teasing-monkey) and [batch 7](#staring-snake-through-keyaki) each added nine monster families. [Trap batch 1](#pitfall-through-summon-trap), [batch 2](#rice-ball-through-large-mine) and [batch 3](#time-bomb-through-gamara-switch) are complete. [Puzzle 100](#solving-feis-puzzles) covers Big Room in batch 2.
- [x] **[Final English review](#final-english-review).** Checked the script, generated labels and title graphics, revised six entries and documented the intentional exceptions.
- [x] **[Full development regression](#full-development-regression).** All 49 suites, 16 boots and 4,339 visual comparisons passed on the reviewed build, including the five suite reruns.

**Open blockers** — None currently identified. Record any new blocker here with the affected screen or save, the evidence and the check that will close it.

Use the 153 documented interactions and their evidence for the wiki. Carry questions about rare variants into [Step 10](#roadmap). The full FXPak Pro playthrough remains Step 11.

## Development history

**Status (2026-12-21)** — The user confirmed that both [Japanese v2.48](#console-test) and the [English pilot](#english-console-check) passed their tests on SNES with FXPak Pro. [Step 9](#step-9-progress) is complete. The [English wiki](#step-10-progress) is live. The separate development build adds [six-letter names and rankings](#names-and-rankings) and [English inventory and menu text](#inventory-and-other-menus), including [Blank Scroll spells](#blank-scrolls), [equipment seals](#equipment-seals), [bestiary and ranking details](#bestiary-and-ranking-details), [dungeon messages](#combat-and-dungeon-messages), [run history and dungeon selection](#run-history-and-dungeon-selection) and [Valley Inn dialogue and signs](#valley-inn-dialogue-and-signs). It also covers [Bamboo Village and companions](#bamboo-village-and-companions), [Summit Town](#summit-town), [Boulder Valley and Cave River Town](#boulder-valley-and-cave-river-town) and [the Land of the Sun and story captions](#land-of-the-sun-and-story-captions). The [puzzle and editor prompts](#puzzle-and-editor-prompts) complete the current scan of the indexed text. The [opening graphics and title screen](#opening-graphics-and-title-screen), [staff credits](#staff-credits) and [60 area names](#additional-area-cards) are in English. A 61st illustrated card retains its intentional scrambled symbols. Fei's puzzle 100 displays all three digits on the title card and status bar. The [font and command audit](#font-and-command-audit) covers the journal clear badges and 54 bitmap slots. The [item and trade replay](#item-names-shops-and-warehouses) checks six-letter item names, payments, warehouse storage and ten storefront icons. The [pot and courier replay](#pots-and-courier-deliveries) checks delivery across adventures and the [High Scores parchment](#high-scores-parchment). The [identification and fusion replay](#identification-and-fusion) checks item names and seal transfers through suspend and restart. The [English Fusion Pot guide](FUSION.md) covers the three [mixed recipe tables](#staff-charges-and-mixed-recipes). The [monster ability replay](#theft-and-item-changes) compares theft and transformation messages with the actual inventory. The [equipment encounters](#curses-and-rust) check curses, rust and seal removal. The [Trapper Bracer replay](#trap-modification) checks changing, breaking and picking up traps. The [Speech Seed replay](#speech-seed-jokes) covers all 24 jokes, the blessed seed and three monster reactions. The [disarming tests](#disarming-and-the-grip-bracer) track dropped gear and Grip protection. The [Daikon tests](#daikon-throws-and-protection) check thrown herbs, protective equipment and missed throws. The [Gaze replay](#gaze-hypnosis) checks involuntary item use and two defenses against hypnosis. The [Skeleton Mage replay](#skeleton-mage-spells) checks all four levels and reflected spells. The [Hermit replay](#hermit-spells) compares the Sapped timer with actual HP changes. The [Dragon replay](#dragon-fire) compares fire damage and Return against both HP totals. The [Tank replay](#tank-shells) checks all four Tanks, including three shots in one turn. The [Bandit replay](#bandit-arrows) covers all five arrow types and the interaction between Misfire, Blast and Return. The [archer replay](#bowya-and-kid-tank) checks all eight ranks, including piercing shots and firing recovered arrows. The [Debuta replay](#debuta-rock-throws) checks how far rocks travel, which defenses work and what happens when Shiren cannot afford the Gitan Shield's full cost. The [weapon replay](#gitan-club-and-toss) checks the Gitan Club and Toss. The [combined seal tests](#combining-weapon-seals) cover nine families, including Urchins before and after they stop. The [Fusion Pot guide](FUSION.md#combining-weapon-seals) lists the matching seals and two tested Exorcist Sickle recipes. The [Sleep and Daze tests](#sleep-and-daze-on-swords) cover seal chances, duration and Dotanuki resonance. The [shield tests](#sleep-and-daze-on-shields) include diagonal hits and point-blank arrows. The [Blind and Mirage sword tests](#blind-and-mirage-on-swords) confirm the herb recipes and explain why Mirage makes a Mamul retreat. The [shield tests](#blind-and-mirage-on-shields) show that one empty tile between Shiren and an archer prevents both effects. The [Seal and Slow sword tests](#seal-and-slow-on-swords) compare special moves and attack frequency. The [shield tests](#seal-and-slow-on-shields) confirm that Seal and Slow swap chances on shields. The [Hex tests](#hex-on-swords-and-shields) cover all six effects on both equipment types. The [Valley Inn sign](#clear-records-at-valley-inn) shows all ten clear records and includes fixes for low scores, faster clears and Final Problem times. The [results replay](#victories-and-defeats) follows victories in all ten ranked dungeons and five defeats through a restart, including the [Golden Condor ending](#impasse-valley-and-the-golden-condor), the Final Problem unlock, Gaibara's pots and [Naoki's meat rewards](#food-god-shrine-rescue-and-rewards). [Kron’s Blessing](#krons-blessing-at-valley-inn) retains all five choices through a dungeon suspend and restart. The replay also checks their effects in play. The [Valley Inn guest](#valley-inn-guest-and-unranked-dungeons) replays check all 33 choices, victories and completion marks after a restart. Development tests so far are emulator-only.

The Japanese baseline is `build/fd2fsmb-v2.48-np.sfc`, built from verified Japan Rev 1 (NP). The old build used the wrong revision and has been renamed `fd2fsmb-v2.48.sfc.invalid`. See [the trace](#the-first-boot-crash).

## The main rule

Two things must both be true of the finished game:

1. **It can be played from start to finish in English.** That covers everything the player reads, including the systems and menus the hack adds.
2. **It works on real hardware**: a Super Nintendo with an FXPak Pro. Emulators are for development and the test suite only.

**If either turns out not to be possible, the project is paused or stopped.** No further work goes into something that will not run on the console. The roadmap is ordered so that the cheapest tests of these two conditions come first, and each is a gate: later steps do not start until it passes.

## Goal

- Produce an English version of FD2FSMB v2.48, reusing the existing English script and engine work wherever the hack left the original text alone.
- Provide [two standalone IPS patches](#latest-english-build) for clean Japanese v1.0 and Japan Rev 1 (NP). No ROMs are committed or distributed.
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
| `tools/regression.py` | Run all development suites, check the build hash and account for visual comparisons. |
| `tools/name_patch.py`, `tools/names.asm`, `tools/test_names.py` | Development build hooks and Mesen tests for player names and rankings. |
| `tools/items.py`, `text/items.tsv`, `text/seals.json`, `text/menus.json` | Item names, description layout, equipment effects and menu translations for the development build. |
| `tools/bestiary.py`, `text/bestiary.tsv`, `text/records.json` | Monster families, shared character names, areas and record text. |
| `text/dungeon.json`, `tools/test_dungeon.py` | Combat, traps, monster abilities, status messages and Mesen replays. |
| `tools/test_abilities.py`, `tools/tests/abilities.lua` | Check theft, Gitan, item changes, pot contents, curses, rust, disarming, Daikon throws and hypnosis against the English messages. |
| `tools/test_mages.py`, `tools/tests/mages.json` | Compare staff effects on Shiren and the caster with the displayed messages. |
| `tools/test_hermits.py`, `tools/tests/hermits.json` | Check all four Hermits, the Status tab, repeat casts, reflected damage and remedies. |
| `tools/test_dragons.py`, `tools/tests/dragons.json` | Check all four Dragons, the Dragon Killer and Dragon Shield pair, Scales, Return and Flame Priest melee damage. |
| `tools/test_tanks.py`, `tools/tests/tanks.json` | Compare each shell with the damage messages, Blast count, resonance and Return. |
| `tools/test_weapons.py`, `tools/tests/weapons.lua`, `tools/tests/weapons.json` | Check Gitan payments, Toss targets, combined seal bonuses and Urchin explosions. |
| `tools/test_weapon_status.py`, `tools/tests/weapon_status.json`, `tools/tests/vision.json` | Check Sleep, Daze, Blind and Mirage on swords, plus the Alert and Clear Mind Bracer combinations with Dotanuki. |
| `tools/test_seal_slow.py`, `tools/tests/seal_slow.json` | Check Seal and Slow on swords, Bowya's counterattack and Dotanuki with the Blessing Bracer. |
| `tools/test_hex.py`, `tools/tests/hex.lua`, `tools/tests/hex.json` | Check all six Hex rolls, repeated copies, matching seals and the resulting monster conditions on swords and shields. |
| `tools/test_shield_status.py`, `tools/tests/shield_status.json`, `tools/tests/shield_vision.json`, `tools/tests/shield_seal_slow.json` | Check Sleep, Daze, Blind, Mirage, Seal and Slow on shields, including what archers do on the next two turns. |
| `tools/test_rocks.py`, `tools/tests/rocks.json` | Check Debuta throws, misses, melee counters and the Gitan Shield's cost. |
| `tools/test_archers.py`, `tools/tests/archers.json` | Check Bowya and Kid Tank projectiles, secondary targets, defenses and recovery. |
| `tools/test_bandits.py`, `tools/tests/bandits.json` | Check the Bandit family’s range, arrows, damage, Power loss, protective equipment and pickups. |
| `tools/journal.py`, `text/journal.json`, `text/ranks.tsv`, `text/choices.json` | Journal labels, rank titles, history counters and choice grids. |
| `tools/test_journal.py` | Mesen tests for the diary, clear badges, transformed stats and 47 menu windows. |
| `tools/town.py`, `text/town.json`, `text/bamboo.json`, `tools/test_town.py` | Dialogue wrapping, sign placement and Mesen tests for Valley Inn, Bamboo Village and companions. |
| `text/summit.json`, `tools/test_summit.py` | Summit Town, Gaibara and the restaurant story, with Mesen replays. |
| `text/valley.json`, `tools/test_river.py` | Roadside encounters, Surala, couriers, Boulder Valley and Cave River Town. |
| `text/story.json`, `tools/test_story.py` | Main story captions, the Golden City inscriptions, staff roll and area cards. |
| `tools/area_titles.py` | Lettering and layout for 32 additional English area cards, using names from `text/records.json`. |
| `tools/floors.asm` | Three-digit support for Fei's puzzle 100 and selection of the second title pointer table. |
| `tools/opening.py` | English copyright screen, four opening cards and title logo. The story replay checks the idle boot sequence. |
| `tools/staff.py` | Staff roll, attribution and final card. The story replay checks all rows and the end marker. |
| `tools/test_jokes.py`, `tools/tests/jokes.lua` | Drink Speech Seeds in Mesen and check the jokes, sound commands and monster reactions. |
| `tools/test_traps.py`, `tools/tests/traps.lua` | Exercise the Trapper Bracer menu, countdowns, interruptions and resulting floor tiles in Mesen. |
| `tools/test_trap_effects.py`, `tools/tests/trap_effects.lua`, `tools/tests/trap_effects.json` | Check ten trap effects and compare the three Floor tab pitfall rules with actual landings. |
| `tools/test_trap_status.py`, `tools/tests/trap_status.lua`, `tools/tests/trap_status.json` | Check nine more traps, recovery turns, food, damage and the Large Mine survival threshold. |
| `tools/test_trap_final.py`, `tools/tests/trap_final.lua`, `tools/tests/trap_final.json` | Check the last eight traps, including Vanish stat rows and the Gamara Switch letter drop. |
| `tools/test_encounters.py`, `tools/tests/encounters.lua`, `tools/tests/encounters.json` | Check Gyazar through Kimen-Musha, including Anchor, level drain, healing, warps and ghost revival. |
| `tools/test_monster_actions.py`, `tools/tests/monster_actions.lua`, `tools/tests/monster_actions.json` | Check Ghost Musha through Impasse Dragon, including possession, transformations, drops, facing and summons. |
| `tools/test_monster_moves.py`, `tools/tests/monster_moves.lua`, `tools/tests/monster_moves.json` | Check Spinning Polygon through Teasing Monkey, including Fullness, traps, knockback, HP loss, theft and movement. |
| `tools/test_monster_final.py`, `tools/tests/monster_final.lua`, `tools/tests/monster_final.json` | Check Staring Snake through Keyaki, including attack range, the Rat alarm, waterway movement and companion abilities and dialogue. |
| `tools/test_prompts.py` | Fei’s puzzle prompt, the trap editor, signed number entry and bitmap labels. |
| `tools/storefronts.py`, `tools/test_trade.py` | Town curtain icons and Mesen replays for item names, shopping and warehouse trades. |
| `tools/test_pot_effects.py`, `tools/tests/pot_effects.lua`, `tools/tests/pot_effects.json` | Check ten pots from Hiding through Todo, including the Hand Trap timer and floor changes. |
| `tools/test_pot_final.py`, `tools/tests/pot_final.lua`, `tools/tests/pot_final.json` | Check nine pots from Gaibara through Surprise, including wall impacts and Water Pot effects. |
| `tools/test_scroll_effects.py`, `tools/tests/scroll_effects.lua`, `tools/tests/scroll_effects.json` | Check ten scrolls from Bigpot through Massacre, including room effects, Rewind and Crisis. |
| `tools/test_scroll_actions.py`, `tools/tests/scroll_actions.lua`, `tools/tests/scroll_actions.json` | Check Detonate through Slippery, including lethal damage, route restrictions, equipment and pot contents. |
| `tools/test_scroll_final.py`, `tools/tests/scroll_final.lua`, `tools/tests/scroll_final.json` | Check Time Bomb through Introduction Letter, including pickup, shop generation, Return and the two map effects. |
| `tools/scoreboard.py`, `tools/test_pots.py` | High Scores artwork and Mesen checks for pots, courier delivery, warehouse collection and scores after a restart. |
| `tools/test_fusion.py`, `tools/tests/fusion.lua` | Identify a bracer and follow fused equipment through suspend, restart, pot breakage and recovery in Mesen. |
| `tools/fusion_guide.py`, [FUSION.md](FUSION.md) | English Fusion Pot reference generated from all three v2.48 recipe tables, weapon weaknesses and English item, monster and seal names. |
| `tools/test_results.py`, `tools/tests/results.lua`, `tools/tests/results.json` | Check all ten victories, the Golden Condor ending, High Scores, journal results, the Valley Inn signs and saved rewards from Food God Shrine and Scroll Cave. |
| `tools/test_kron.py`, `tools/tests/kron.lua`, `tools/tests/blessings.lua`, `tools/tests/kron.json` | Check the blessing sign, five selections, dungeon saves, ranking labels and gameplay effects. |
| `tools/test_guest.py`, `tools/tests/guest.lua`, `tools/tests/guest.json` | Check all six categories offered by the guest at Valley Inn after the Condor rescue. |
| `tools/test_guest_clears.py`, `tools/tests/guest_clear.lua`, `tools/tests/guest_clears.json` | Check unranked victories, the return to Valley Inn and saved marks for all 33 choices. |
| `tools/test_puzzles.py`, `tools/tests/puzzles.lua`, `tools/tests/puzzles.json` | Solve puzzles 1 and 100, return to Fei and check both pages after restarting. |
| `tools/test_clear_records.py`, `tools/tests/clear_records.lua`, `tools/tests/clear_records.json` | Check the Valley Inn sign, scores, steps and fastest times across ten boards and reboots. |
| `tools/test_bestiary.py` | Mesen replays for all bestiary pages, Sound test, rankings and weapon and shield icons. |
| `tools/test_seals.py` | Check every named seal in full equipment windows, equip a +25 sword and remove the eighth seal from a sword and a shield in Mesen. |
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
| Step 9 development build with the first 49 illustrated area cards | `021688b1e3e49a435adff3b2dae57ae14b86a72c` | 6,291,456 |
| Step 9 development build with No-Pickup badge and Store label | `b05aa6edbdd1c969ec994ddc0f239829319f5a42` | 6,291,456 |
| Step 9 development build with storefront icons | `da40e440d4592e4d1ce9a71814c7ce88022f7ced` | 6,291,456 |
| Step 9 development build with High Scores parchment | `fc50bb3e384726ce3fadfec4fb298e8bf1e095d0` | 6,291,456 |
| Step 9 development build with the revised Speech Seed punchline | `e72c864ab7b78f1cefe6b479176168e58a499c93` | 6,291,456 |
| Step 9 development build with revised Antidote and Misfire text | `d19f682a4648ca45be037830ab70fe59bfdf1c5a` | 6,291,456 |
| Step 9 development build with revised Echo and Clear Mind text | `e23977a397e91dca309c652622ece833a6ae851d` | 6,291,456 |
| Step 9 development build with revised blindness and level loss messages | `da13ee09ec0e8bb3328f9a555f0a95a6f57fe725` | 6,291,456 |
| Step 9 development build with Hermit spell and Status wording | `ed1b2fdd8a2ea9acffc3d66b30d6e73d704ddbaf` | 6,291,456 |
| Step 9 development build with Dragon Shield, Scales and Return wording | `15ccfe6a95a59d1267e00466304196b231cbe6df` | 6,291,456 |
| Step 9 development build with Mine Nabari Shield and Blast wording | `428bda9e84677c6b4824f76c3f29daf7b31bfacf` | 6,291,456 |
| Step 9 development build with Bomb Arrow, Misfire, Power and arrow count text | `509b23fbeaa47ee4ef1dcde2cfd49a01c54bbbf3` | 6,291,456 |
| Step 9 development build with single-line arrow hits and revised Wood, Iron and Silver Arrow descriptions | `c3d1e636f8f45f5ad23873d764bbe91ba1f952f0` | 6,291,456 |
| Step 9 development build with Battle Counter and Gitan Shield descriptions and seal text | `b942da09dfce45f814bc10726e8f26dc2efb3738` | 6,291,456 |
| Step 9 development build with the Gitan Club description and Gitan and Toss weapon seal text | `07441da34a44f71a3ee99cb67b83e91bc6d9fd6e` | 6,291,456 |
| Step 9 development build with the revised Hex description | `86338eecdca6905c77c4f7f64481242abe31e7c1` | 6,291,456 |
| Step 9 development build with the Scroll Cave dialogue fix | `3f489aabae54d7a3bb54fed755f26e4ca554ed4d` | 6,291,456 |
| Step 9 development build with Naoki's dialogue adjustment | `27a9c5f757ce28542ee28442885fc1de4c1b5e73` | 6,291,456 |
| Step 9 development build with the Monster menu and countdown fixes | `1882f53fd6a3c5bd185fe4ad3b10581b1a9f56a2` | 6,291,456 |
| Step 9 development build with the late dungeon cards | `85c9dd59537b03a22917b0e9999b0b9b0926d9bf` | 6,291,456 |
| Step 9 development build with the one-line Puffer HP loss message | `4d7b8fb6ae309976695ef93164f3aeef98fea4f2` | 6,291,456 |
| Step 9 development build with ten revised pot descriptions | `c41068f7acf8796d9c7d8a6116205329b5db7729` | 6,291,456 |
| Step 9 development build with the final nine pot descriptions | `ab480b2c56743f09a3bf5c8f787af937c47d2184` | 6,291,456 |
| Step 9 development build with Bigpot through Massacre reviewed | `ef128c55ac46c7baae4ffa96da95255fde2e4d4a` | 6,291,456 |
| Step 9 development build with Detonate through Slippery reviewed | `a36286cb999f4569f5be5a81638e3234e15d915a` | 6,291,456 |
| Step 9 development build with the final ten scrolls reviewed | `9029f608c0238e4064383076601ab3b89555e20b` | 6,291,456 |
| Step 9 development build after final English review | `84b8a41d36a06416af6d808532c66ef800145b2b` | 6,291,456 |
| English IPS from Japanese v1.0 for the final Step 9 build | `41c8423bb5113e429a6d68ba77e99950b1a687c7` | 1,300,385 |
| English IPS from Japan Rev 1 (NP) for the final Step 9 build | `91fb38567acc411541169b54908b8b9724c47897` | 1,002,860 |
| Step 11 cracked bracer label | `b4cd0fa7f4feada33d6c04d4f35487bc761be2ea` | 6,291,456 |
| English IPS from Japanese v1.0 with the bracer fix | `5dcbcf2a1ca4a492d9fd4b2c62952bff5a8eb2fe` | 1,300,385 |
| English IPS from Japan Rev 1 (NP) with the bracer fix | `ce7816dd2acbcddca9663f349995fed5d7329479` | 1,002,860 |
| Invalid original + author’s Japanese IPS, reject | `79bb0c3dfcbf86795fc4df85ace0ca10ba348cd7` | 6,291,456 |
| English reference ROM | `44bcf5f7a3373a472b33979fef975e84700b9e10` | 4,194,304 |

RetroArch's local `Nintendo - Super Nintendo Entertainment System.rdb` lists CRC32 `824AA6B5` for Rev 1 (NP), `AF5703EE` for the original and `06DA6FFF` for the separate Virtual Console release. The author’s Japanese IPS requires NP. The [English patches](#latest-english-build) support both cartridge revisions. The original's hash matches `shiren.sha1` in the disassembly. A clean build of [aeon-genesis-fixes at 332fcab](https://github.com/joey-astrologo/shiren/commit/332fcab25d0196866d8fc4b52cabadabdcc769b1) matched the English reference byte for byte. The older `shiren-aeon-genesis.sha1` in that branch differs from this build.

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
python3.11 tools/test_clear_records.py
python3.11 tools/test_results.py
python3.11 tools/test_kron.py
python3.11 tools/test_guest.py
python3.11 tools/test_guest_clears.py
python3.11 tools/test_puzzles.py
python3.11 tools/test_descriptions.py
python3.11 tools/test_spells.py
python3.11 tools/test_seals.py
python3.11 tools/test_bestiary.py
python3.11 tools/test_dungeon.py
python3.11 tools/test_traps.py
python3.11 tools/test_trap_effects.py
python3.11 tools/test_trap_status.py
python3.11 tools/test_trap_final.py
python3.11 tools/test_encounters.py
python3.11 tools/test_monster_actions.py
python3.11 tools/test_monster_moves.py
python3.11 tools/test_monster_final.py
python3.11 tools/test_jokes.py
python3.11 tools/test_abilities.py
python3.11 tools/test_mages.py
python3.11 tools/test_hermits.py
python3.11 tools/test_dragons.py
python3.11 tools/test_tanks.py
python3.11 tools/test_bandits.py
python3.11 tools/test_archers.py
python3.11 tools/test_rocks.py
python3.11 tools/test_weapons.py
python3.11 tools/test_weapon_status.py
python3.11 tools/test_shield_status.py
python3.11 tools/test_seal_slow.py
python3.11 tools/test_hex.py
python3.11 tools/test_journal.py
python3.11 tools/test_town.py
python3.11 tools/test_summit.py
python3.11 tools/test_river.py
python3.11 tools/test_story.py
python3.11 tools/test_pots.py
python3.11 tools/test_pot_effects.py
python3.11 tools/test_pot_final.py
python3.11 tools/test_scroll_effects.py
python3.11 tools/test_scroll_actions.py
python3.11 tools/test_scroll_final.py
python3.11 tools/test_fusion.py
python3.11 tools/test_trade.py
python3.11 tools/test_prompts.py
```

The development build passed the 16 boot cases. The Mesen replay verified the default name on the keyboard and journal, dungeon suspension, a new process and the restored floor. The 124,898-byte development text payload switches banks at IDs 1906 and 3944. The assembly occupies CPU addresses `$57:8000–84B7` (ROM file offsets `0x578000–0x5784B7`) after the author's item tables. The installer checks for zeroes there and checks the original bytes at each hook.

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

These checks do not establish compatibility with arbitrary Japanese or older saves. The [clear-record tests](#clear-records-at-valley-inn) check best times across restarts. Test version changes, later dungeons and hardware persistence before release. The [ranking detail tests](#bestiary-and-ranking-details) cover a selection of the records.

### Run history and dungeon selection

**Run history** on the journal menu shows nine statistics. The author's notes in `冒険の履歴.txt` distinguish the current Wanderer score from the cumulative counters. Dungeon clears exclude Fei's puzzles and the guest's [unranked victories](#unranked-victories-and-completion-marks). The puzzle counter includes repeat solves. Floors reached also counts visits to towns. The history heading and counters use IDs 3505–3514, called from ID 3504. The translation keeps the original events and number formats, including the two ten-digit Gitan fields.

The journal rank combines one of 97 prefixes with one of 25 titles. CPU routine `$49:B800` adds separate indices to text IDs 3584 and 3776. The legendary prefix is at ID 3839. [Rank names](text/ranks.tsv) use a starting ID followed by consecutive entries. The builder leaves the intervening blank slots alone, adds a space after the prefix and checks the longest combination against the 192-pixel row. The translation adds no save fields.

[Journal and menu text](text/journal.json) and [debug item labels](text/choices.json) use the native window descriptors at CPU `$4B:F800` (ROM file offset `0x4BF800`). Each 13-byte descriptor pairs a dialogue key with a menu text ID, dimensions and cursor settings. The builder positions the columns with the installed font. Fei's two grids use different events for their completion marks and count down each column. The practice grid has a separate event for 91F. The four scrambled symbols on the special dungeon screen are intentional. The author's `ダンジョン.txt` describes this dungeon as scrambling numbers including HP and damage. Mesen shows the four symbols at ID 3243, matching the standalone name at ID 3358.

Run `python3.11 tools/test_journal.py` for 55 reviewed regions in `build/journal-*/screens/`.

- The replay opens Run history on a fresh suspended adventure, then supplies large example counters and a long rank on a private save. It also opens Debug settings and Difficulty.
- A display test forces the transformed and 10K Road branches. **Skill** and **Back** fit beside **Map** and **Other**. The test checks 4,660 steps, 123 attack and 234 defense.
- For the 47 choice windows, the replay substitutes a dialogue key at CPU `$C3:EDF7` when opening **Other**. The game draws each native window with its own cursor. The test supplies a mixture of completed and incomplete flags, checks the text pointers and cancels each menu. This verifies layout, including both pages of Fei's puzzles, town services and the abbreviated debug grids. The [guest replay](#valley-inn-guest-and-unranked-dungeons) checks his actual destinations and story requirement. Other menus still need gameplay coverage.

### Solving Fei's puzzles

**Fei can offer both pages after a single puzzle solve if the three main story clears are in place.** The first invitation opens puzzles 1–50 directly. After the Golden Condor, Food God Shrine, Scroll Cave and one puzzle, talk to Fei about the new dungeon. Decline and speak to him again to choose **Fei's puzzles 1–50**, **Fei's puzzles 51–100**, **Final Problem** or **Quit**. Leave valuables in the warehouse before entering. Shiren started each puzzle empty-handed, including after receiving the first reward.

The check at CPU `$C1:4065` and `$49:8000` tests mask `$17` in WRAM `$7E:D2AB`. The three story bits are `$01`, `$02` and `$04`. Solving puzzle 1 set bit `$10`. The Final Problem bit `$08` is outside the mask. Declining the invitation sets Fei's event to 3. The next conversation opens menu 2509. The second page adds 50 to the cursor index at CPU `$47:6200`.

<details>
<summary>Solutions checked in v2.48 for puzzles 1 and 100</summary>

- **1.** Move northwest, west, north, east, north and east. Follow the right wall north and then the top wall west to the stairs.
- **100.** Walk one square north. Attack the wall in front of Shiren, then step north again. The hidden Big Room trap opens the room and lets Shiren see farther. The stairs lie ten squares straight south of the trap. Before the trigger, the staircase at (6, 14) was inside a wall. Its terrain changed from `$E0` to `$00` while its stair tile stayed `$83`.

**A message in the floor layout.** South of the stairs, 66 traps spell オツカレサマ (“Nice work!”). The puzzle's trap list starts at ROM file offset `0x56D880`. Plot the entries of type `$EB` on rows 16–20 to see the message. The English build preserves the original trap positions.

</details>

Run `python3.11 tools/test_puzzles.py` for 21 reviewed regions in five private Mesen processes under `build/puzzles-*/`. The [controller replay](tools/tests/puzzles.lua) starts with the [Final Problem victory](#victories-and-defeats) journal to place Shiren inside Fei's house. It supplies the three other story bits once before the first invitation. Both puzzle maps, moves, rewards and marks use the game's own logic. The runs received a Heaven Scroll and a blessed Vision Herb. Rewards are randomized at CPU `$47:6280`.

The game sets one bit per puzzle at CPU `$47:5000` using the zero-based puzzle number. The first check landed in bit 0 at SRAM file offset `0x3E70` and the last in bit 3 at `0x3E7C`. Fresh processes opened each page from the same two-solve save and checked every mark. Resuming replayed the last reward and mark without adding another solve. The counter at SRAM file offset `0x3E8E` stayed at two. Dungeon clears stayed at one, and rankings, names and best times stayed intact.

### Valley Inn guest and unranked dungeons

**After rescuing the Golden Condor, talk to the guest immediately to Shiren's left inside Valley Inn.** Choose Yes to open six categories. The eight-entry window at ID 3252 appears in the layout tests. The guest uses ID 3233 in v2.48 and offers 33 choices across six submenus. B returns from a submenu to the categories. Press B again to decline.

| Category | Choices in row order |
|---|---|
| Short dungeons 1 | Surala Rescue, Match Cave, Dark Pit, Hidden Mine, Undying Valley, Spirit Stream |
| Short dungeons 2 | Still Forest, Gold Cliff, Cursed Land, Food City, Mt. Amnesia, Proving Ground |
| Bring gear | Sealed Room, Endless Inn |
| Classic dungeons | Old Table Mt., Old Shrine, Old Scroll Cave, Old Final Test |
| Practice | Trial Dojo from 11F, 21F, 31F, 41F, 51F, 61F, 71F, 81F or 91F |
| Special rules | Test Floor, Log Marsh, Mamul Cave, four scrambled symbols, Spirit Pool, New Test |

Run `python3.11 tools/test_guest.py` for 110 reviewed regions in 44 private Mesen processes under `build/guest-*/`. The [controller replay](tools/tests/guest.lua) starts from the [Condor victory](#impasse-valley-and-the-golden-condor) journal. Only the locked comparison masks the returned clear bit at CPU `$47:218A`. The guest then directs Shiren to the barkeep. The other visits use the earned unlock. The cursor counts down columns. The game maps categories at CPU `$47:22D0` and looks up the route and start index at `$46:5100`. The replay checks the menu, destination, area record, floor digits and rendered [title](#additional-area-cards) for every choice.

- **Bring gear** kept the Big Rice Ball and Katana in their original slots. Sealed Room starts on 10F and Endless Inn starts on 1F.
- **Practice** begins on Trial Dojo 1F for preparation. The test places stairs beside Shiren and selects Climb. Both the next title card and the status bar showed the requested floor for all nine choices.
- A separate defeat in the first destination of each category returned Shiren to Valley Inn with an empty bag. The tests set 1 HP and zero Fullness, then wait. The 11F practice loadout included a Revival Herb. It restored 60 HP and became a Weed. A second collapse ended that run. None of the six defeats entered the ranking routines or changed saved scores, names or best times.

### Unranked victories and completion marks

**All 33 choices returned Shiren to Valley Inn and showed a check beside the cleared choice after a restart.** The [guest's menu](#valley-inn-guest-and-unranked-dungeons) keeps its own records. The Condor victory remained the only clear in Run history. Ranked badges, scores, six-letter names and best times were unchanged.

| Category | Take the stairs here to finish |
|---|---|
| Short dungeons 1 and 2 | 30F for all twelve |
| Bring gear | Sealed Room descends from 10F to 5F. Endless Inn requires level 99 on 99F. |
| Classic dungeons | 30F for Old Table Mt. and 99F for the other three |
| Practice | 19F for the 11F choice, 29F for 21F and so on through 99F for 91F |
| Special rules | 10F for Test Floor and the scrambled name, 5F for Log Marsh, Mamul Cave and Spirit Pool, 3F for New Test |

Endless Inn usually sends Shiren to the floor matching his level. At level 98 on 99F the stairs led to 98F. At level 99 on 98F they led to 99F. Neither earned a mark. The game handles this at CPU `$47:45A0` before the exit check at CPU `$47:9440`. The final floors come from ROM file offset `0x4D6600`, with a separate table for Practice at ROM file offset `0x479430`.

The victory routine at CPU `$47:1EA0` uses one-based bit numbers from ROM file offset `0x4D6680`. The 33 choices use 25 flags at CPU `$B1:7ED2–7ED9` (SRAM file offsets `0x3ED2–0x3ED9`). Practice shares flag 23 and keeps nine individual bits at CPU `$B6:7F02–7F03` (SRAM file offsets `0xDF02–0xDF03`). Clearing 91F and then 11F on the same journal left `0x0101` there. Both marks appeared together after restarting.

Run `python3.11 tools/test_guest_clears.py` for 107 reviewed regions in 71 private Mesen processes under `build/guest-clears-*/`. The [replay](tools/test_guest_clears.py) selects each destination through the guest. On the loaded map the [test script](tools/tests/guest_clear.lua) sets the final floor counters, supplies the level for Endless Inn, puts enemies to sleep and places stairs beside Shiren. The game handles the stair command, victory, return and save. A fresh process reopens the menu and checks each mark against its label. These checks skip the intervening floors.

### Valley Inn dialogue and signs

[The town script](text/town.json) adds 95 dialogue and message entries and 25 signs. These include the barkeep and his daughter, the pot expert, the warehouse guard, Fei, the travelers who teach the controls and a selection of conversations after reaching the Land of the Sun. The pilot already supplies the entrance sign and Mugura's question and **Yes** reply. The guest who points you to the barkeep uses ID 3248 in v2.48. Leave the event at the old ID 1673 intact.

[The layout code](tools/town.py) wraps words at 210 pixels, reserves 84 pixels for a six-letter name and 128 for an item, and centers signs within 224 pixels. Keep at most four lines between clears, including lines added by `{next}`. An earlier version of Sabu's Blank Scroll tip (2236) put the end of the Purify explanation on a fifth line. Mesen showed the next page without that line. The shorter tip and the warehouse guard's trade introduction (3166) now fit. Heiji's examples (2227) use the Katana and Wooden Shield base values of 6 and 3 from the table at ROM file offset `0x0342BD`.

Run `python3.11 tools/test_town.py` for 131 reviewed regions in `build/valley-*/`, including 73 for Valley Inn and 58 for [Bamboo Village and companions](#bamboo-village-and-companions).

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
- Two Valley Inn fixtures display the Fusion Pot lesson and handoff, the Way of Traps, the meal's effects, Naoki's fee and the gift of Bufoo's Staff. These check text pointers and layout. The [Scroll Cave replay](#scroll-cave-rescue-and-rewards) checks Gaibara's pots and the [Food God Shrine replay](#food-god-shrine-rescue-and-rewards) checks Naoki's meat rewards. Full quest progression and payment still need gameplay coverage.

### Boulder Valley and Cave River Town

[These 112 entries](text/valley.json) cover Surala and her parents, the three courier destinations, roadside encounters, the inn conversation, the two later towns and the Three Trials warning. Surala's mother uses **Lala** throughout, matching actor ID 517. Courier choice 1736 now says **Send item**. The choice table at ROM file offset `0x4BF800` links it to questions 1725, 1732 and 1734. The cart destination question 2148 uses a separate menu.

Run `python3.11 tools/test_river.py` for 49 reviewed regions in `build/river-*/`. The tests run on private saves.

- Two 8F runs force the encounter roll and place the chosen character one tile east, updating both the character coordinates and the map. One sends a Big Rice Ball with the courier to Valley Inn and checks the item name in his acknowledgement. The [pot replay](#pots-and-courier-deliveries) follows an accepted or declined pot delivery through defeat and the next visit to the warehouse.
- The rescue run chooses **Take along** in Neburi Mine, then places a stair and advances the dungeon index to 7 before using it. The game handles the escort and reunion flags. The replay checks both parents' reactions, event values 3 and 2 at WRAM `$7E:D2A0` and `$7E:D31D`, Surala's thanks and Lala's offer to use the depot. The skipped floors still need a continuous escort playthrough.
- A separate 14F run reaches Boulder Valley before the rescue and talks to Lala. Another takes the stairs from Table Mountain 21F to Cave River Town and reads the White Falls Inn sign. Use dungeon 1 and indices 7 and 12 to reach these entrances. A direct jump to a town can leave the entrance coordinates unset.
- The Valley Inn dialogue fixture checks Yabume's warning, Koppa translating the dog's advice, Mugen Ravine and the woman's decision to travel. It also checks Pekeji's IDs 1884 and 1885. The bank boundary that originally fell inside 1884 has moved.

**Area graphics.** Development title records 1–17 cover Valley Inn through Mugen Ravine. The original space between the old font table and the bitmap could hold only 54 literal 76-byte cells. The development build changes the title decompressor's source bank at CPU `$C5:CD20` from `$DC` to `$5E`. It checks that the destination is empty, copies the native graphics at the same low addresses and installs the English cells starting at ROM file offset `0x5E2000`. The text packer stops before this bank. The pilot retains its original layout. Spirit Cave, Boulder Valley and Cave River Town use eight-pixel strips from the English reference to match the travel menus.

### Land of the Sun and story captions

[The story script](text/story.json) covers 72 entries. These include the Golden City reveal, opening narration, Koppa's introduction, the ending, the six inscriptions and the Waterfall Cave warning. Caption layout reserves space for a six-letter player name. The game draws the text progressively. The prologue stops drawing on a scene change, so even a short line can be cut off if earlier captions take too long. Keep the original cue delays. Check that ID 1599 finishes and that Koppa gets to say “Huh?” at 1616.

Development area records 18–24 add **Genma Trial**, **Dragon Trial**, **Final Trial**, **Land of the Sun**, **Golden City**, **Foot of the Rainbow** and **Waterfall Cave**. The renderer uses one byte per cell, reserving `F0–FF` for layout commands. Records 1–17 use high slots. Records 18–28 keep their original development allocations in the low slots. The [additional area cards](#additional-area-cards) share English cells and use the remaining slots. The trial cards use strips from the English reference arranged to match the journal. The travel label at ID 1259 matches the rainbow card.

Run `python3.11 tools/test_story.py` for 144 reviewed regions in `build/story-*/`. The test checks text pointers, cue order, completion and rendered lettering.

- The opening plays from a normal idle boot. Disposable copies enter the prologue and ending directly with Shiren's name on a private save. The original movie scripts run without input. The test captures the finished subtitles at both display resolutions. IDs 1623 and 1624 have no slots in the movie cue table at ROM file offsets `0x46819–0x4694E`. A separate copy substitutes them for the first two opening captions to check their layout.
- The Land of the Sun run sets the floor index and its mirror to 17 and uses the normal entrance coordinates. It follows Koppa into the Golden City. The test changes the sign marker in work RAM to read all six inscriptions through the city's sign handler. ID 2199 switches from centered lettering back to Koppa's reply.
- Five other runs supply area IDs 36–38 and 41–42 to the banner renderer in Valley Inn. A dialogue fixture displays ID 2200 and checks a restaurant conversation across a bank boundary. Toshio's farewell (ID 1905) starts at CPU `$5B:FFFB` and continues into bank `$5C`. IDs 1906, 1907 and 1908 start at `$5C:0029`, `$5C:006B` and `$5C:00E3`. A complete run through the trials, boss and ending still needs gameplay coverage.

### Dungeon title cards and floor numbers

[The builder](tools/build_english.py) composes these four names from columns of the local English graphics, matching text IDs 1261–1264. **Fei's Puzzle** uses letters from the original **Fei's Problem** and **Mountain Stream** cards plus a new lowercase z. Shortening and reordering the other titles leaves room for two digits and a blank column before each name.

| Record | Area ID | Title | Numbers checked in Mesen |
|---|---|---|---|
| 25 | 72 | Fei's Puzzle | 99, 100 |
| 26 | 64 | Final Problem | 10 |
| 27 | 48 | Food God Shrine | 16 |
| 28 | 56 | Scroll Cave | 9, 99 |

The [story replay](tools/test_story.py) enters Fei's puzzles by setting dungeon type 8, floor and mirror at CPU `$C6:0AB1` in private runs. The game reads its own floor records and draws the title and status bar. See `build/story-*/banner72_100/title.png` and `hud.png`. These are separate entries into 99 and 100. The [puzzle replay](#solving-feis-puzzles) plays through 1 and 100 and returns to town. For the other three dungeons, the replay supplies the area and floor to the Valley Inn renderer. It checks the title record, individual digit calls and rendered lettering across the full screen width.

The hack expanded Fei's puzzles to 100 and kept two-digit number routines. The last floor record at ROM file offset `0x06183C` supplies 100 with the number flag set. The title used 10 as the tens digit, leaving a broken number. The status bar showed **/0F**. [Two local helpers](tools/floors.asm) fix these displays in the development build.

- CPU `$C5:CCE8` calls `$C5:F700`. For tens value 10 it draws a zero and a leading one beside the units digit. Other tens go to the original digit routine at `$C5:CDB0`.
- CPU `$80:E9AC` calls `$80:FD00`. For 100 it uses the spare column to the left of the floor field. Other values use the original status renderer. The blanking loop at `$80:DFBC` includes that column on unnumbered floors. The bank `$00` copy stays intact.

### Additional area cards

**The ROM has 61 illustrated cards.** The English build labels 60 of them in English. The other card repeats the same four scrambled symbols as its Special rules menu entry. The English reference ends at empty record 29. The v2.48 table at ROM file offset `0x4D5800` has 128 ten-byte records. An earlier count stopped at 52 and missed another 12 illustrated records after a run of blank layouts. Reusing their Japanese tile indices produced fragments of unrelated English names on entry. The builder now scans all 128 records and the unit test checks them against the full area map at ROM file offset `0x4C8A00`.

[The lettering tool](tools/area_titles.py) combines words and letters from the reference artwork with hand-drawn glyphs. The development build stores literal English data at ROM file offsets `0x5E2000–0x5E73B7`. The first table uses 233 of 240 available indices. The [lookup helper](tools/floors.asm) at CPU `$C5:F717`, called from `$C5:CD0D`, reads pointers from `$4D:1700` below record 64 and `$5E:E000` from 64 onward. The second table contains 49 English cells and one pointer to the original scrambled symbol. Both tables use bank `$5E` and the same decoder. The pilot keeps its original graphics.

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

The [story replay](tools/test_story.py) checks the additional titles through record 52 against reviewed Mesen captures. For example, `build/story-*/banner75_99/title.png` shows Last Room on floor 99. The tests supply the area and floor at the Valley Inn renderer. They verify the native record selection, digit sequence and full-width lettering. The [guest replay](#valley-inn-guest-and-unranked-dungeons) enters all of the following areas through their menus and checks the title and floor digits together.

| Record | Area ID | Title | Observed floor |
|---|---|---|---|
| 64 | 144 | Old Table Mt. | 1 |
| 65 | 145 | Old Shrine | 1 |
| 66 | 146 | Old Scroll Cave | 1 |
| 67 | 147 | Old Final Test | 1 |
| 68 | 148 | Endless Inn | 1 |
| 72 | 152 | Proving Ground | 1 |
| 73 | 153 | Trial Dojo | 1 and all nine practice starts |
| 96 | 160 | Log Marsh | 1 |
| 97 | 161 | Mamul Cave | 1 |
| 98 | 162 | Four scrambled symbols | 1 |
| 99 | 163 | Spirit Pool | 1 |
| 100 | 164 | New Test | 1 |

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

### Final English review

The development build for the Step 9 regression run is `84b8a41d36a06416af6d808532c66ef800145b2b` (SHA-1). The [script checks](tools/tests/test_english.py) cover all 4,096 entries. The active entries now decode using the same restricted font and icon set as the live Mesen tests. The review found no unexpected Japanese in the indexed text or clipping in the screens checked. Dialogue outside the replay routes has static checks only.

**Player instructions.** In Fei's first puzzle, **Other → Suspend** returned Shiren to Valley Inn and Fei offered another try. **Give up** displayed the restart question. Fei's instructions at 2124 and 2126 are correct. Customer 2284 previously told a shopper who couldn't pay to suspend and return to the inn. The new tip explains how to return the unpaid item with **Put**. The [trade replay](#item-names-shops-and-warehouses) checks the result.

**Item descriptions.** Speech Seed now says it makes Shiren crack a joke. The Introduction Letter explains that writing **Letter** on a Blank Scroll gives no shop bonus. Strengthening, Weakening and Fusion Pots use the same plural “staffs” as Gaibara and the [Fusion Pot guide](FUSION.md). All five changed descriptions and the customer's three screens were reviewed in Mesen. Compared with the preceding build, changes are confined to the six text entries, their intervening pointers and the checksum. The text occupies 124,898 bytes with bank splits at IDs 1906 and 3944.

**Labels and illustrations.** The journal, command pages and bestiary replays checked generated labels, all 54 bitmap slots and 433 names. All 128 area records were checked for illustrated layouts. The 61 cards include 60 English titles and the intentional symbol card. A new check matches all 24 named guest choices to the area map and title text. The other nine choices are starting floors for Trial Dojo. The guest title review used existing Mesen captures for all 33 choices. The opening, staff roll, captions, town and floor title replays ran during review before the six text edits. The edits left the graphics unchanged.

**Intentional exceptions.** The inactive Japanese spell table at 1202–1235 remains intact. The active [Blank Scroll system](#blank-scrolls) uses English. Full-width spaces provide padding, 414 and 417 keep fixed-width digits, and 3409 and 3410 keep circle and cross symbols. The scrambled name at 3243 and 3358 matches title record 98. Japanese icon descriptions are decoder annotations. “New Item” and “In development” represent the author's reserved slots. The [unindexed gaps](#translation-worklist) and [alternate menu graphics](#font-and-command-audit) include original data outside the reviewed display paths.

**Verification.** The revised build passed 63 unit tests, 16 emulator boots from four initial save states, suspend and resume, 219 Info windows, 229 spell inputs and four ground checks. On that build the selected Mesen suites matched 441 rendered regions. The [full regression](#full-development-regression) subsequently passed on the same build. Only the earlier Japanese baseline and English pilot have console confirmation.

### Full development regression

On 2026-12-21, all **49 emulator suites** passed on development build `84b8a41d36a06416af6d808532c66ef800145b2b` (SHA-1). The [reproduction commands](#automated-tests) include the Japanese round trip, which matched all 6,291,456 bytes, and the 63 passing unit tests.

| Check | Result |
|---|---|
| Initial save RAM | All 16 boots passed with `FF`, `00`, `60` and seeded random data in Mesen, bsnes, bsnes 2014 Accuracy and Snes9x. All four showed the English opening. Within each emulator the four frame 3000 screenshots were byte-identical. |
| Diaries and records in Mesen | Suspend and resume preserved the dungeon. The pilot journal reopened and resumed after renaming. All ten boards passed, including the 61,000 clear, faster time outside the top 20 and separate Final Problem clock. All 33 unranked victories kept their marks after restart. |
| English display in Mesen | All 4,339 region comparisons across 52 reference sets matched. This includes repeated screens. The separate line checks passed for 219 Info windows. The spell replay passed 229 inputs and four ground checks. |

**Reruns.** 44 suites passed on the first run. Five reported screenshot differences. The [Kron](#krons-blessing-at-valley-inn) stat windows still used references from before the Fullness spacing fix. The nine reviewed screens showed the expected gear values and complete percentages. The other four suites sampled moving or disappearing messages. The level-up and Seal and Slow captures now wait for scrolling to settle. The Flame Priest capture comes before the message closes. The Airslash comparison follows both moving damage lines, retaining all 225 columns and 27 rows of lettering. All five suites passed on rerun. An independent check of the saved masks from the 44 first passes and five reruns matched every final reference. No game code, translation or save layout changed during regression.

The victory routes use shortcuts and some ranking checks use synthetic results. These tests cover selected routes and screen regions. The development build still needs the Step 11 console playthrough after the English guide.

### Puzzle and editor prompts

The 4,096-entry development text table now passes a check for untranslated literal text outside the original spell table (IDs 1202–1235). Those entries stay in Japanese. The [active Blank Scroll lookup](#blank-scrolls) uses English spellings. The check allows full-width spaces, fixed-width digits at 414 and 417, and the circle and cross symbols at 3409 and 3410. It skips control arguments and icon descriptions. The [font and command audit](#font-and-command-audit) checks the symbols and generated text exercised by the replays.

Run `python3.11 tools/test_prompts.py` for 20 reviewed regions in `build/prompts-*/screens/`, including 14 [bitmap pages](#font-and-command-audit). Each run uses private saves.

- The dialogue fixture supplies puzzle prompt 2473 and actor index 134 so `{strvar:00}` expands to **Seismologist Fei** (ID 585). It checks the instructions for repeating the last puzzle with **00** and picking one at random with **Cancel**. This checks the wording and layout. The normal v2.48 puzzle choices use the two [numbered grids](#run-history-and-dungeon-selection). The fixture does not establish whether the older prompt is reachable.
- The editor fixture substitutes dialogue key 3265 when opening **Other**. The game reads menu 3264 and expands eleven `FBFF` events, each of which draws a trap name and a range marker. Each name occupies 87 pixels, the marker takes 25 and the gap takes eight. This keeps the second column aligned with the 120-pixel cursor stride. An explicit break before the sixth row keeps **Break trap** in the lower right. The replay moves the cursor to it and cancels. The [Trapper Bracer replay](#trap-modification) reaches the same editor through **Set** and checks what the choices do.
- In the same run, key 2377 opens the signed number editor. It draws IDs 412 and 413 with the English plus and minus glyphs. The replay enters **+11**, changes the sign and confirms that the editor returns the byte `F5` (−11).

### Font and command audit

The [Mesen hooks](tools/tests/glyphs.lua) record the first frame for each font index at CPU `$C4:B882` and each bitmap index at `$C4:A6E9` and `$C4:A768`. The development gameplay and item description tests write these decimal indices to `glyphs.tsv` beside the screenshots. [The runner](tools/test.py) rejects missing font activity and any index outside the reviewed sets. The pilot deliberately mixes languages and is exempt.

- **Journal clear badges.** ID 3083 uses twelve `FDFF` events. The test supplies the eleven clear flags during the draw at CPU `$49:B8C0`, then restores the original bytes. The expected lookups are a spacer, the Condor and IDs 3084–3093. One icon the character list calls reserved, glyph `0436` at ID 3090, actually showed 拾 for No-Pickup Cave. The new **NP** monogram uses the same 17-pixel advance. Only the bitmap at ROM file offset `0x1CE380` changes for this badge. See `history/badges.png` in the journal results.
- **Command bitmaps.** The prompt test reopens the rice ball menu 14 times. At CPU `$C4:9F38` it substitutes four display indices per page and cancels without executing an action. Slots 0–37 include the two disabled kana switches, now both blank. The local English reference retained 倉庫 in slot 25. **Store** fits its three 8-pixel strips at ROM file offset `0x3A864A`. Slots 38–53 include equipment and status symbols, **Sell**, counts 1–10 and a blank. Review `bitmaps/cmd00.png` through `cmd52.png`. This exercises every slot from 0 to 53. Which actions can actually select slot 25 remains unconfirmed.
- **Alternate menus.** Japanese graphics remain in the ROM at file offsets `0x3A8D90`, `0x3A8DC0`, `0x3A8DF0` and `0x3A8E7F`. The dispatch at CPU `$4A:5100` draws indexed text for **Skill** (3074), **Back** (3075) and the alternate trap command **Set** (2530). The journal and dungeon replays check those paths.

The development build with **Store** passed 43 unit tests, 16 boot cases, 706 rendered region comparisons and 219 item description checks. The 107 Mesen traces recorded 98 distinct font indices and all 54 command slots. Compared with the previous area-card build, 67 bytes changed across the badge and two command graphics, plus four checksum bytes. The save format, ranking data and text pointers are unchanged.

A font index alone cannot detect a wrong English word, a reused Latin slot or lettering drawn by a separate tile loader. Keep reviewing screenshots and adding gameplay paths.

### Item names, shops and warehouses

Run `python3.11 tools/test_trade.py` for 50 reviewed regions in `build/trade-*/screens/`. The [controller replay](tools/tests/gameplay.lua) uses private Mesen saves. The tests check the rendered text, live pointers and the results of each transaction.

- **Name an item.** The fixture substitutes a Clumsiness Bracer (158) for the starting Big Rice Ball at CPU `$C3:0295`. Shiren sees a yellow **Platinum Bracer**. Choose **Name**, type **ABCDEF**, suspend on 1F and resume in a second process. The game regenerates the starting item, so the same hook supplies the bracer type again. The green **Bracer:ABCDEF** matches pixel for pixel after resume. The equip message and equipped entry also show the name. Only the game writes the name and identification flags.
- **Buy and sell.** Follow the [Bamboo Village shortcut](#bamboo-village-and-companions) through Pekeji's scene. Take a Big Rice Ball, try to pay with zero Gitan and check that it remains unpaid. The fixture then supplies 1,000 Gitan at WRAM `$7E:893F`. Paying 200 leaves 800. Putting down a rice ball and accepting the shopkeeper's offer of 50 leaves 850. The test checks the stock flag at each step.
- **Return an unpaid item.** After the failed payment, step one tile into the shop. Use **Put** on the Big Rice Ball marked 200, walk back and talk to the shopkeeper. The shopkeeper thanks Shiren, the item returns to stock and the balance stays at zero. The `shop_return` replay checks the bag, position, ownership and Gitan. In a separate check, trying to put it down in the doorway failed.
- **Trade and store.** Ask the Valley Inn guard for a Club before registering it (3162), after setting the registration bit at WRAM `$7E:D500` with zero points (3163), then with three points at `$7E:D520` (3164). The game charges one point and gives Shiren a Club. Put it on the warehouse floor, leave the building, re-enter and retrieve it. The test checks coordinates, points, bag contents and matching Club labels. The [pot replay](#pots-and-courier-deliveries) checks warehouse deliveries between adventures. Leaving an item by hand through a whole adventure remains a separate check.

**Curtain artwork.** The map loader at CPU `$80:D6F7` reads 32-byte tiles from the shared atlas. Tile 1 starts at ROM file offset `0x20150C`. The [installer](tools/storefronts.py) replaces ten painted characters with pictograms, keeping the blue fabric, circular border and original palettes. The warehouse uses a chest, the inn a bed, the tavern a mug and the rankings a trophy. The other icons show a cart, sword, Gitan bag, steaming bowl, deposit arrow and pot.

The unit test checks all 115 tile lists from the pointer table at ROM file offset `0x200000`. Each map set that loads a design includes all four cells. The replay checks the warehouse and inn in place and previews the other eight designs in those same two doorways using temporary ROM copies. Their native locations still need visual review.

The storefront build passed 44 unit tests, 16 boot cases, 753 rendered region comparisons, 219 item descriptions and 229 spell inputs. Compared with the **Store** build, 1,004 bytes changed in the atlas plus four checksum bytes. Restoring the original 40 tiles and recalculating the checksum reproduces the previous build byte for byte. The game code, text and save layout are unchanged.

### Pots and courier deliveries

Run `python3.11 tools/test_pots.py` for 45 reviewed screen regions and seven private Mesen processes. The tests follow the [8F shortcut](#boulder-valley-and-cave-river-town) to Neburi Mine. At CPU `$C3:0295` they substitute an identified four-space pot for one floor item, move it into the second bag slot and leave the starting Big Rice Ball in the first. The courier walks away while Shiren fills the pot, so the delivery tests place him beside Shiren again before the conversation. The game handles the menus, transfers, defeat, warehouse and scoring.

- **Holding Pot.** Use **Put In**, then **See → Take**. The rice ball moves into the pot and returns to the bag. Free space changes from four to three and back to four. Messages 203 and 204 use the original item names.
- **Storage Pot.** The rice ball leaves the bag and the pot has three uses left. After a Debuta defeats Shiren, reopen the save in a fresh process, walk from Valley Inn to the warehouse and retrieve the Big Rice Ball at (4, 4).
- **Courier.** Offer the filled Holding Pot. The warning at ID 1729 says its contents will disappear. Accepting sends the pot and triggers ID 1737. After defeat and restart, the pot is unidentified and appears as **Slanted Pot[3]** in this run. The item type is still 180. **See** shows **Empty**. The rice ball is gone and the fourth space does not return.
- **Decline.** Choose **No** at the same warning. ID 1726 appears and the pot still contains the rice ball before defeat. The warehouse square is empty on the next adventure.

The three restart tests use the previous process's save without editing inventory, map or identification data on return. They check the native ranking checksum, Shiren's six-letter name and the expected score and place, then compare the ten boards after the warehouse visit. The fixtures cover Valley Inn. Other depots, a full warehouse and other pot effects still need tests.

### High Scores parchment

The journal's **Rankings** window and the post-defeat parchment use separate renderers. The latter kept 風来人番付 in the background and 位 after each number even when every indexed message was English. [The installer](tools/scoreboard.py) composes **High Scores** with the English area lettering. It replaces the rank suffix with a period in the 16×14 numeral bitmap at ROM file offset `0x19A050`. The score positions, native ranking code and save layout are unchanged.

The tile pointer at ROM file offset `0x34003F` now points to CPU `$D9:AA00–BDE9`, before the staff roll at `$D9:C000`. The source stream at ROM file offset `0x34AC27` remains intact. The loader at CPU `$C4:6DF4` counts command `09` toward the 128-tile transfers. Literal command `20` skips that counter. Nine later cells reuse parts of the heading and need their original paper colors supplied explicitly. The final Mesen comparison with the storefront build changed only the 50 heading cells out of 299. The replay checks the entire decoded tile set, the heading and both black and red rank numbers. See `storage/high_scores.png` in `build/pots-*/`.

The High Scores build passed 45 unit tests, 16 boot cases, 798 rendered region comparisons, all 219 item descriptions and 229 spell inputs. Reverting the new graphics stream, pointer and suffix and recalculating the ROM checksum reproduces the storefront build byte for byte. These results cover emulation only.

### Inventory and Other menus

In the development build, text IDs 764–993 hold item names. Add 595 to get the corresponding plain description ID. The 219 rows in `text/items.tsv` include seven entries the author marked as in development. The other eleven description slots are blank in v2.48 and remain byte-identical. Some items that were placeholders in the older English game have new effects in this hack. Use the Japanese v2.48 text for those. The builder wraps descriptions at 210 pixels using the installed font and rejects a fourth line.

The development build also translates unidentified item names, 110 seal effects and a selection of item messages. Short English names in brackets identify the seals in both Info and the Unseal Scroll menu. All 38 command bitmaps use the hack's existing command indices, including **Other** at index 6. The item action window is five tiles wide so **Remove** fits (width at ROM file offset `0x049D3E`).

- The Mesen `--menus` replay checks 45 screen regions. It uses controller input and supplies three extra Dungeon descriptions to check the [text bank boundary](#gitan-club-and-toss). It opens actions and descriptions for a Big Rice Ball, a Powerup Scroll and Wood Arrows, equips and removes the arrows, visits **Status**, **Floor**, **Combos** and **Dungeon**, checks the first item guide page and opens the **Give Up** confirmation.
- `tools/test_descriptions.py` reuses the Info window on a private save and substitutes the nested name and description IDs. All 219 pairs rendered with the expected row counts and no overflow. The screenshots are in `build/descriptions-*/`. This checks layout only. The [seal tests](#equipment-seals) exercise the separate equipment windows. Individual item behavior still needs gameplay coverage.
- The [puzzle and editor replays](#puzzle-and-editor-prompts) cover the last prompts identified by the text scan.

### Bestiary and ranking details

**Other → Bestiary** has 433 named entries across four levels. The [family table](text/bestiary.tsv) uses hexadecimal row numbers. Rows `01–3B` and `CA–D9` have four names each, including item categories and the author's placeholder labels. The middle 133 rows (`3C–C0`) share one set of names across all levels. Most come from the local English reference. ID 527 is a second Shopkeeper in v2.48. Rows `C1–C9` remain blank at each level. New monster names are English localization choices based on the Japanese hack. The bestiary permits 128 pixels, but each name must also fit the [99-pixel combat limit](#combat-and-dungeon-messages). The level-three Keyaki entry at ID 2905 shares its final **ki** and terminator with ID 2906.

[Record text](text/records.json) includes places, defeat and victory messages, ranking labels, blessings and clear records. The renderer places some figures and names on fixed tiles. Preserve the spacing commands on IDs 1270, 1273, 1275, 1278, 1301 and 1309. Removing padding can clip player names or the fullness percentage even when a label looks short enough. ID 3465 starts two bytes into the difficulty prompt at ID 3464.

`tools/test_bestiary.py` checks 62 rendered regions in Mesen and verifies the live text pointers. Screenshots go to `build/bestiary-*/screens/`.

- Controller input visits 49 list screens, checks every row in order, opens Gitan Mamul's stats, toggles **Attack** to **Special** and wraps **Sound test** from 000 to 999.
- The ranking replay opens the first six preset records, including one with 140% maximum fullness. Two additional views temporarily substitute equipment flags when the renderer reads work RAM. They check both icons on both equipment rows. The native routines at CPU addresses `$4F:0300` and `$4F:0320` draw tiles `$27CE` and `$27CC` for bits `$80` and `$40` respectively. The test restores each byte immediately after the read.
- The replay covers names and layout. The [monster ability replay](#theft-and-item-changes) checks selected attacks in combat. The [clear-record tests](#clear-records-at-valley-inn) cover the Valley Inn sign. The [results replay](#victories-and-defeats) covers victories in all ten ranked dungeons and five defeats. [Kron’s Blessing](#krons-blessing-at-valley-inn) checks the sign, each short label in the saved results and gameplay after resuming.

### Clear records at Valley Inn

Read the sign at (30, 17) from the road just south of it. **Clear records** lists ten dungeons. The sign takes the highest score among clears on the selected board, except on **10K Road**, where it takes the fewest steps. It compares the fastest clear on the board with a separately saved time. A defeat with a higher score, fewer steps and a shorter time won none of these comparisons.

The menu at CPU `$46:21C0` lists dungeon IDs 1–7, 19, 16 and 15 in that order. The board table at `$4D:6700` and timer table at `$49:BEC0` agree for all ten choices. The timers start at `$B6:6000` (save file offset `0xC000`). Each slot holds seconds, minutes and hours with a stride of four bytes. `$B6:602F` is the timer format marker. The six-letter name extension starts at `$B6:6100`, well beyond the timers.

The English development build [corrects three v2.48 record bugs](tools/scoreboard.py). Routing the Final Problem time changes one code byte and two header checksum bytes relative to the previous development build (`e6c34135c1cfaa7a6ad9e84dd2f3d5f7ca800882`). The ranking order, save layout, text and hardware-tested pilot are unchanged.

- **Low scores.** At CPU `$46:226A` the sign tested the upper half of the score a second time. It reported “No clears recorded” for a 61,000-point win. The second read now checks the low half. A board without a clear still shows the original message.
- **Faster times.** The writer at `$49:BE00` required each component of the new time to be no larger than its saved counterpart. The comparisons at `$49:BE2F` and `$49:BE3C` now stop at the first unequal component, starting with hours. Two full boards previously kept 2h 20m 10s after faster finishes outside the top 20. After the fix and a restart, Food God Shrine showed 1h 30m 15s and Scroll Cave showed 2h 19m 59s. A one-second improvement also saved. Slower attempts and a tie preserved the best times.
- **Final Problem times.** The original writer at CPU `$49:BE1B` read the route at `$7E:D62B`. Both Impasse Valley and Fei's Final Problem use route 10 at victory. A 99F Final Problem clear wrote its time of 1m 08s to Impasse Valley (save file offset `0xC000`) and left Final Problem (`0xC00C`) empty. The writer now reads `$7E:D62C`, the same dungeon ID used to select the ranking board. Impasse Valley uses ID 1 and Final Problem uses ID 4. A repeat of the same ending wrote only the Final Problem time.

The sign can hide a misrouted time when the clear still appears in the top 20. To check the independent timer, the test fills the Final Problem board, then submits a faster one-point clear. That run misses the board. On restart, the sign shows 1m 08s for Final Problem and still shows 1h 02m 03s for Impasse Valley.

**Older saves keep their recorded times.** The save has no marker to distinguish a misrouted time from a genuine Impasse Valley record. In Mesen, opening a pre-fix journal and reading both signs left the clocks, rankings, clear count and name bytes unchanged. The sign could still show the Final Problem time from the first-place entry.

Run `python3.11 tools/test_clear_records.py` for 31 reviewed regions in `build/clear-records-*/screens/`. The [disposable fixture](tools/tests/ranking_fixture.asm) feeds synthetic results through the game's time writer, sort, name and checksum routines. Fresh Mesen processes use the normal development ROM and controller input to walk to the sign. They check message arguments, pointers, screenshots and the saved records. The tests include a full Demon Cave board on which a faster time saved without displacing any of the 20 names. They do not play through each dungeon. A private save from the Hex build displayed the previously hidden 61,000 points and a faster time still on its board. The rankings, name extensions and saved times stayed byte-identical. The fix cannot recover a past time that was never saved and is absent from the board.

### Victories and defeats

Run `python3.11 tools/test_results.py` for 203 reviewed regions under `build/results-*/screens/`. The [Mesen script](tools/tests/results.lua) follows the final turns through the High Scores parchment or the Golden Condor ending. A fresh process opens **Rankings** from the journal, selects the dungeon and opens the saved entry. The checks compare text lookups, the six-letter name, score, cause, floor, time, clear count, badge and board checksum. No test writes the outcome or inserts a score directly.

All ten victory routes follow the road out of Valley Inn with Shiren. The fixture skips to the target floor during map generation. [Impasse Valley](#impasse-valley-and-the-golden-condor) ends with a boss fight and the Golden Condor rescue. [Food God Shrine](#food-god-shrine-rescue-and-rewards) and [Scroll Cave](#scroll-cave-rescue-and-rewards) end with a conversation. For the other seven routes, the fixture uses the existing stairs on 10K Road and places stairs on a free neighboring tile elsewhere. In both Fei dungeons and Demon Cave it puts monsters to sleep on the last dungeon floor. These seven routes use **Climb** in Fei's Extra and **Descend** in the other six. The game checks the floor and awards the result. The test scores and times reflect these shortcuts.

| Dungeon | Tested clear floors | Result text ID | Badge bit at CPU `$B1:7ED0` |
|---|---:|---:|---:|
| Impasse Valley | 30F | 1283 | Condor event flag |
| Food God Shrine | 16F, 98F, 99F | 1284 | `01` on 99F only |
| Scroll Cave | 16F, 98F, 99F | 1285 | `02` on 99F only |
| Final Problem | 99F | 1286 | Event flag instead |
| Fei's Extra | 99F | 3360 | `04` |
| Pot Cave | 50F | 3361 | `08` |
| 10K Road | 99F | 3362 | `10` |
| No-Pickup Cave | 99F | 2410 | `20` |
| Golden Room | 99F | 2411 | `40` |
| Demon Cave | 99F | 3363 | `80` |

**Fei's Final Problem takes two descents.** Leaving 99F brings Shiren to the village whose sign reads “The far side of the world.” The clear bit is still off. Taking the existing stairs at (47, 17) runs the event at CPU `$C1:5D54`. It sets bit `08` in WRAM `$7E:D2AB`. The results screen shows “Solved Fei's Final Problem!” above Fei's preset. Shiren returns to Fei's house in Valley Inn for the two-page exchange at ID 2218. By the time the game updates the timer, the live map is already Valley Inn. The saved result still shows Final Problem, 99F, 1,049,000 points and 1m 08s.

Two separate boots check the same journal. One opens the saved ranking. The other continues, declines Fei's puzzle, walks outside and reads both signs. Kron's Blessing shows Wanderer and the records sign reports the winning score and time. This route skips the earlier floors and uses the game's own clear event, save and unlock logic.

Golden Room's 99F card says **Last Room**. The clear check, ranking selector and timer use dungeon ID 18. The stored route is 16. Both IDs map to the Golden Room board and timer. The 10K Road detail shows **Steps** and the two steps saved by this replay. The other nine victory routes show **EXP**.

**First place can come from a defeat.** A Cranky Tank killed Shiren on 99F of Demon Cave. The 49,000 points took first on an empty board, so “A new champion!” appeared. The parchment and journal both reported “Cranky Tank defeated you.” The clear count, badge and best time stayed unset. Taking the stairs instead gave 1,049,000 points and saved a clear.

Four more tests resume a private 1F journal with the custom name ABCDEF. Waiting for a Kid Tengu uses controller input alone. For starvation the fixture sets 1 HP and an empty stomach. For the Poison Arrow Trap and Log Trap it sets 1 HP and places a trap underfoot, then selects **Step**. Each defeat reached 16th place on the Impasse Valley board. The second page and detail screen retained all six letters. The Log Trap result uses the original general wording, “Blown away by a trap.”

These tests cover a victory in each ranked dungeon. They skip the earlier floors. The full console playthrough remains pending.

### Impasse Valley and the Golden Condor

**Defeat Mashoku Bug, walk north to the exit and choose Go On.** Shiren frees the Golden Condor, and the game saves the clear before the ending movie starts. The journal lists the run under **Impasse Valley**. Its detail screen says “Returned from Table Mountain.” and shows **Waterfall Cave**, 30F. All three names describe the same clear.

The [Mesen replay](tools/tests/results.lua) uses route 10, index 20 and the entrance coordinates from the Foot of the Rainbow transition at ROM file offset `0x455348`. It reduces the boss from 250 HP to 1 and puts the eight other monsters to sleep. Shiren dodges, lands the killing blow and earns 9,999 EXP, reaching level 22. The invisible actor in slot 10 must stay awake. Its script at CPU `$C2:26D5` makes the exit at (15, 4) passable. The replay picks up a Katana and uses that exit. It supplies no further input during the rescue or ending.

The rescue sets bit `01` at WRAM `$7E:D2AB`. The game has returned to Valley Inn by the time it saves the score. The result keeps route 10 and area 42. Ranking ID 1 selects the Impasse Valley board and the first best-time slot at save file offset `0xC000`. The [Final Problem timer](#clear-records-at-valley-inn) and the other eight slots stayed empty. The replay checks all 35 ending caption cues, the 169 staff rows, the end marker and **The End**.

Two fresh Mesen processes use the same save. The first checks Shiren's first-place entry and details. The second checks the Condor badge, resumes inside Valley Inn and walks out to read the records sign. Both showed 1,014,910 points and 1m 35s for this shortened run. The journal's general play clock continues beyond the winning time.

### Leave one bag slot free for dungeon rewards

**Make room before talking to Naoki or Gaibara.** With all 20 slots full, both characters announced the gift and the game ended the run. The ranking and badge survived a restart, but the gift was missing. With one free slot, the gift occupied slot 20 and survived the restart.

Four additional Mesen checks used the 99F encounters below. The fixture filled 19 or 20 free item slots with Medical Herbs before talking to the NPC. On restarting, the 19-herb journals held the herbs plus Guard Meat or a Dividing Pot[10]. Both 20-herb journals still held exactly 20 herbs. The gift routines in both builds call CPU `$C1:0157`, which takes the full-bag branch at `$C1:016F` when the bag already holds 20 items. Those routines match the Japanese v2.48 ROM byte for byte. These checks were separate from the automated results suite.

### Food God Shrine rescue and rewards

**Answering Yes to Naoki clears Food God Shrine.** He asks whether Shiren is looking for rare meat. Yes gives Shiren meat and sends him back to Valley Inn while Naoki stays behind. No lets Shiren keep exploring. In the 99F refusal test, Shiren stayed on 99F with an empty bag, no clear, no badge and no best time.

Naoki's appearance check at CPU `$C1:631D` compares the floor with 16. He was absent on 15F and present on 16F, 98F and 99F in the tested layouts. Each accepted offer set bit `02` in WRAM `$7E:D2AB`. Only 99F also set badge bit `01` at CPU `$B1:7ED0`. The High Scores parchment and the journal both showed “Returned from Food God Shrine.” The saved floor and time belonged to Food God Shrine even though Shiren was already back at Valley Inn when the game updated the timer.

| Floor | Meat in the bag after restart | Attack | Defense | Test score |
|---|---|---:|---:|---:|
| 16F | Face-First Warrior Meat | 20 | 10 | 1,008,500 |
| 98F | Face-First Warrior Meat | 20 | 10 | 1,049,500 |
| 99F | Guard Meat | 100 | 0 | 1,074,000 |
| 99F | Guard Dog Meat | 50 | 25 | 1,074,000 |

The reward routine at CPU `$49:831A` creates item 224 with monster ID 30 before 99F. On 99F it uses one random bit to choose monster 74 or 75. The regular replay got Guard. A second 99F replay set that bit at CPU `$49:8334` to exercise Guard Dog. Both let the game create the item. The [test](tools/test_results.py) compares the monster named in ID 2535 with the gift, the bag on returning to town and the bag after a restart. A separate boot opens the saved ranking.

Each replay skips the earlier quest and starts the encounter with an empty bag. As in Scroll Cave, the fixture uses the 2F template for 15F and 16F, the dedicated entries for 98F and 99F, and moves the generated NPC next to Shiren. It puts monsters to sleep and uses controller input for the conversation.

In ID 2535 a line break after “Oh, really?” keeps “I just found some rare meat myself.” together. Compared with the Scroll Cave build, only ROM file offsets `0x5CBAF9` and `0x5CBB15` changed. The space and line break traded places. All text pointers stayed the same.

### Scroll Cave rescue and rewards

**Talking to Gaibara can clear Scroll Cave from 16F.** His appearance check at CPU `$C1:5F74` compares the floor with 16. In the tested layouts he was absent on 15F and present on 16F, 98F and 99F. The floor check alone does not guarantee an encounter. In a separate 99F layout all 19 other character slots were occupied and Gaibara was absent. The rescue sets bit `04` in WRAM `$7E:D2AB`. All three rescues counted as clears and saved the correct floor and time on the Scroll Cave board. Only 99F set the additional badge bit `02` at CPU `$B1:7ED0`.

| Rescue floor | Gift named in the dialogue | Bag after restarting these journals | Test score |
|---|---|---|---:|
| 16F | Blessing Pot | Gourd-like Pot[3] | 1,010,750 |
| 98F | Blessing Pot | Gourd-like Pot[3] | 1,051,750 |
| 99F | Dividing Pot | Skinny Pot[10] | 1,050,500 |

The bag names are unidentified aliases in these runs. They can differ between adventures. ID 2170 displays the real item name. The reward routine at CPU `$49:8240` creates item 199 before 99F. On 99F it creates item 182 and sets its capacity to 10. The test checks the item and capacity at handoff, on returning to Valley Inn and after restarting. The 16F replay also checks Gaibara breaking three pots and his message for Saruyama.

The [results replay](tools/tests/results.lua) uses the 2F map template for 15F and 16F, setting the floor before generation. It uses the dedicated 98F and 99F entries. The fixture moves the generated Gaibara beside Shiren and puts the monsters to sleep. Controller input starts the conversation. Two fresh processes open the journal ranking and inspect the bag independently. These three first rescues use separate journals and skip the events leading to the cave.

**Repeat visit.** A separate replay continues the 16F journal and skips to 99F. This shortcut carries the previous pot into the cave, so the replay checks only the repeat conversation and second gift. After Shiren answers Yes, the prompt still occupies two lines. ID 2532 used to push the word “this.” onto a page of its own. The new final line, “Still, you came all this way. Take this.”, fits in 196 of 210 pixels. The Dividing Pot announcement follows on a new page.

The Scroll Cave build changed only text entry 2532 compared with `4d7890ef1b501d63bff88bc82aa6e4e03a147b9a`. Its six-byte reduction shifts later pointers but leaves both bank boundaries in place. Outside the text table and payload only the header checksum and complement changed.

### Kron's Blessing at Valley Inn

Run `python3.11 tools/test_kron.py` for 72 reviewed regions in 29 private Mesen processes under `build/kron-*/`. The author's notes say clearing Fei's Final Problem unlocks the sign beside the clear records in front of Fei's house.

A fresh journal lets Shiren walk through the empty square at (31, 17). The [test script](tools/tests/kron.lua) supplies only bit `08` of event flag `17` (hex, WRAM `$7E:D2AB`) before the game builds the interaction map. The scenery check at CPU `$46:3100` runs later. Setting the bit there alone produces a visible sign that Shiren cannot read. The test checks both the map marker and the conversation. The [Final Problem victory replay](#victories-and-defeats) separately confirms that the game sets the bit and unlocks the sign across a restart without the flag fixture.

The replay selects each option with the controller, reads **Current** on the sign again and cancels with B. It explicitly switches from Trapper back to Wanderer. Valley Inn displays “You can't suspend right now.” The replay walks east, suspends on 1F of Old Cedar-lined Road and starts a fresh process. All five choices survived with the same value at WRAM `$7E:D52E`.

| Sign | Choice in WRAM | Code in saved result | Journal label |
|---|---:|---:|---|
| Wanderer | 0 | 1 | Walker |
| Trapper | 1 | 2 | Trap |
| Ally | 2 | 3 | Ally |
| Monster | 3 | 4 | Foe |
| Aura | 4 | 5 | Aura |

After checking the restored state, the fixture sets 1 HP and an empty stomach to end each run. The game writes the blessing code in the existing 40-byte ranking entry at byte offset 12. Each run scored 50 points and placed 16th. A third process opens the Impasse Valley result and checks the short label next to the location. The six-letter name and board checksum survived. The [gameplay tests](tools/tests/blessings.lua) reuse the journals from the sign in 13 additional Mesen processes. They leave the saved blessing unchanged.

**Equipment and combat.** The fixture converts two items to a Katana +6 and Bronze Shield +8 and equips both through Tools. The replay checks the menu against the calculated values at CPU `$46:41A2` and `$4E:642F`. Three routes also put two sleeping Mamuls with 1 HP beside Shiren and force the hit rolls. The game calculates damage and EXP.

| Blessing | Sword / Shield | Observed behavior in this setup |
|---|---:|---|
| Wanderer | 12 / 12 | Two kills earned 4 EXP. |
| Trapper | 9 / 9 | The same kills earned no EXP. A Mamul walking onto Sleep Gas fell asleep and gave Shiren 2 EXP without a bracer. Under Wanderer the same move gave no EXP and left the Mamul awake. |
| Ally | 6 / 6 | No companions appeared on Old Cedar-lined Road. On Food God Shrine 1F, Zato-Kechi, Oryu and Pekeji joined with 32, 42 and 47 HP respectively. |
| Monster | 12 / 12 while human | Equipping both items brought the initial 25-turn countdown down to 23. Shiren became a Mamul for 25 turns, then returned to human form. |
| Aura | 9 / 9 | The first kill gave the awakening warning and the second triggered Super mode. Both equipment values rose to 24 and returned to 9 on 2F. Shiren kept the 4 EXP. |

The Ally and Wanderer comparisons substitute Food God Shrine 1F at floor entry before the game generates the actors. Only Ally produced the three companions. The replay also talks to Oryu. This checks the party on arrival. Access to the shrine from town is a separate question.

**Monster's Back command.** Both prompts use ID 2754. “Change back” overflowed the choice window in Mesen. **Stay** and **Revert** fit the original 48-pixel column. Status uses ID 4008 in both forms, so **Change** now labels the turns until the next change in either direction.

- At 15 HP and 97.5 Fullness, Stay preserved the form and Fullness. Revert left 90 Fullness and 25 turns on the human countdown. Neither choice spent a turn.
- With 5 Fullness supplied after the transformation, Revert left zero Fullness. The turn passed, the countdown read 24 and hunger took 1 HP.
- With zero Fullness the game displayed the hunger warning and kept Shiren in monster form without offering a choice.

For the player guide, the v2.48 routine at CPU `$46:3DC1` subtracts half of **current HP** from Fullness, down to a minimum of zero. At CPU `$46:3E23` it checks whether at least 0.5 Fullness remains. If so, reverting costs no turn. Separate Mesen checks at 15 HP confirmed the cutoff. Starting with 7.9 Fullness showed 0 left and spent a turn. Starting with 8.0 showed 1 left and spent no turn. The prompt rounds the remaining Fullness to a whole number.

### Combat and dungeon messages

[Dungeon text](text/dungeon.json) supplies 428 entries, including attacks, monster abilities, status changes, item effects, hunger warnings, Monster Houses, traps, control hints and companion messages. The [Speech Seed](#speech-seed-jokes) has 23 regular jokes and a special challenge. The pilot, menu and dungeon translations together cover every literal string in IDs 0–363. Control-only entries, the empty ID 183 and the separate data after it stay intact.

The game can queue several calls at CPU address `$C6:2525` on a single turn. ID 32 names the attacker and ID 8 reports damage taken. ID 44 names both combatants and ID 9 reports damage dealt. The two-line box pauses for input if the first message takes both lines. Keep ID 44 on one line. Two 99-pixel names plus 24 pixels of English text use 222 of the 224 available pixels. ID 61 takes the defeated name from variable `87` and ID 7 gives EXP.

The 30 trap names at IDs 2784–2814 also supply the modification rows at IDs 3280–3310. The builder pads each name to 87 pixels before event `FAFF`. IDs 2787 and 3283 stay blank. The three-tile command at index 33 reads **Step** in **Trap → Step / Ignore**.

`tools/test_dungeon.py` checks live text pointers, message order, arguments and 15 rendered regions. The screenshots are under `build/dungeon-*/screens/`.

- In one controller-only run Shiren takes a hit from a Kid Tengu, fights back and gains EXP. In another he dodges an attack and eventually falls. A separate width test substitutes two 99-pixel display names in the same fight.
- Two private item fixtures supply a five-use Trap Pot or a Sleep Herb in the starting slot. The game selects an Unequip Trap, handles stepping on it with no gear, and processes sleep and recovery in the other run.
- The alternate trap test temporarily supplies mode 1 when the game reads work RAM at CPU `$7E:D52E`. It checks **Set / Ignore** and stops before selecting an action. The normal trap run still checks **Step / Ignore** and the result.
- Other monster abilities and unusual item combinations still need in-game review. The screen checks cover representative sequences.

### Speech Seed jokes

Choose **Drink** on a Speech Seed. The seed disappears and Shiren spends one turn. The game shows the joke number, waits for **A**, displays the setup and waits again. Joke #1 has a two-line setup. Joke #17 has a second pause before “I'm just the floor master!” Joke #7 now reads “Do a little Seoul searching!” so the pun stays on the same screen as the question.

In v2.48 the handler at CPU `$C2:8720` calls `$4F:57A0`. An ordinary Speech Seed rolls from 0 through 22. Zero selects ID 343 and the others select IDs 2688–2709. A blessed seed first tests the low bit of a random byte. An even byte picks #24 (ID 2710), a challenge to play without herbs. An odd byte falls back to the ordinary roll.

Run `python3.11 tools/test_jokes.py` for 25 encounters and 83 reviewed screen regions in `build/jokes-*/screens/`. The [replay](tools/tests/jokes.lua) replaces the starting Big Rice Ball in private copies of a first-floor journal. Controller inputs open the inventory and select **Drink**. The game selects #15 and blessed #24 unaided. The other encounters supply random bytes before the game chooses the text. The blessed fallback changes only the low bit of the first roll and lands on #8.

- The tests check inventory, turns, message order, live text pointers and the frame at which the text engine reads sound command `$A7`. Audio playback still needs a listening check.
- Three encounters move a Bean Bandit next to Shiren and supply a separate reaction roll at CPU `$C2:8750`. The bandit falls for 17 damage and awards 5 EXP, freezes, or gets angry and attacks. These outcomes depend on the reaction roll independently of the joke number.
- Shortening #7 saved 12 bytes. Rebuilding with the old line reproduced the High Scores build. Only ID 2693, the later pointers and the ROM checksum changed.
- The revised build passed 46 unit tests, 16 boot cases, the menu and dungeon replays and 229 spell inputs. All 219 item description screenshots matched the last run byte for byte.

### Trap modification

With a **Trapper Bracer** equipped, stand on a trap and choose **Trap → Set**. **Take** removes the trap and gives Shiren a one-use Trap Pot. **Step** triggers the trap deliberately. **Edit** opens the list of changes. **Quit** leaves the trap alone. The letters beside the choices indicate how long the work takes.

Run `python3.11 tools/test_traps.py` for 16 encounters and 53 reviewed screen regions in `build/traps-*/screens/`. The [replay](tools/tests/traps.lua) supplies an identified Trapper Bracer and a five-use Trap Pot on a private 1F journal. Shiren equips the bracer and presses the pot. The game creates a Poison Arrow trap and supplies the choices. Each run selects through the controller. Up to three isolated Mesen processes run at once.

| Marker | Countdown | Choices on this floor |
|---|---:|---|
| [S] | 1 | Spring, Log Trap, Unequip Trap, Mirage Gas, Poison Arrow, Summon Trap |
| [M] | 5 | Mine, Large Mine, Spoil Trap |
| [L] | 15 | Trap Maker |
| [L] | 40 | Pitfall |

The game draws the list at CPU `$7E:C196` across rows but returns the cursor index down columns. The tests check all eleven positions against the target type and countdown at CPU `$B1:7F55` and `$B1:7F54`. The turn counter at CPU `$7E:D3B0` advances once before the first countdown check. During work the original square is empty. ID 3274 names Shiren on intermediate turns. On completion ID 2418 names the new trap and the floor tile holds `$E0` plus its type. Selecting Poison Arrow again also runs the countdown.

- **Break trap** clears the tile and displays ID 3272 without spending a turn. Checking **Floor** then finds nothing. Canceling the list or choosing **Quit** preserves both the trap and turn count.
- **Take** leaves the original pot at four uses and adds a second pot with one use. After editing to **Log Trap**, **Step** triggers the log, moves Shiren and deals 5 damage in this replay.
- Two tests place the same awake Bean Bandit beside Shiren before confirmation. A hit interrupts the Mine edit, shows ID 3275 and leaves the square empty. The same hit on the Spring edit's last turn still allows completion. In both cases the enemy attacks again. Compare `interrupted/result.png` and `last_turn/result.png`.

These runs check one floor's list and the Log Trap's effect. [Fei's puzzle 100](#solving-feis-puzzles) checks the hidden Big Room trap. The [gameplay tracker](GAMEPLAY.md) lists the effects left to check.

### Pitfall through Summon Trap

**Check Other → Info → Floor before stepping on a pitfall.** The Pitfall line tells you where Shiren will land. The [Mesen replay](tools/tests/trap_effects.lua) opened the tab and compared its prediction with the actual destination.

| Where Shiren stepped | Floor tab | Result in v2.48 |
|---|---|---|
| Impasse Valley 2F | Stay on this floor | Same square on 2F |
| Pot Cave 2F | Next floor | 3F |
| Fei's Extra 3F | Previous floor | Monster House on 2F |
| Fei's Extra 2F | Previous floor | Monster House on 1F |

The dungeon notes in `ダンジョン.txt` say Shiren stays on the same floor through Fei's Extra 2F. The v2.21p entry in `更新履歴.txt` specifically changes 2F to return Shiren to 1F. The English Floor tab and the v2.48 replay agree with that change.

Run `python3.11 tools/test_trap_effects.py` for 15 scenarios and 36 reviewed regions under `build/trap-effects-*/screens/`. The [checks](tools/test_trap_effects.py) use a private copy of the same suspended 1F journal for each scenario. They put a visible trap beneath Shiren and select **Trap → Step**. The four Floor tab tests place stairs to the east. For Pot Cave and Fei's Extra the script supplies the route and floor before map generation. The game handles the fall, destination and enemy placement. The Rust Trap tests supply one piece of equipment at a time.

| Trap | Observed effect on the test floor |
|---|---|
| Pitfall | Shiren took 7 damage and stayed on Impasse Valley 1F. The four additional falls above cost 7 or 8 HP each. |
| Bear Trap | The counter started at five. After the trigger turn, four attempts to move east failed. The fifth moved Shiren one square. |
| Spring | Shiren moved from (20, 17) to (15, 26) on the same floor with all 15 HP. |
| Poison Arrow | HP fell from 15 to 8 and Power from 8 to 7. Both changes appeared together on the second page. |
| Rust Trap | The Katana and Bronze Shield each went from +2 to +1 in separate runs. The message named the correct equipment type both times. |
| Sleep Gas | The timer started at five. Four messages said Shiren could not act. He woke with five turns elapsed, including the trigger turn. |
| Mine | HP fell from 15 to 8. The Big Rice Ball became a Grilled Rice Ball in the same inventory slot. |
| Trip Stone | The Big Rice Ball landed one square east. Moving there picked up the same item. |
| Alarm Switch | All five sleeping monsters woke. The floor still had nine monsters. |
| Summon Trap | Four Kid Tengu appeared next to Shiren and acted immediately. Three attacks hit and one missed. Shiren had 10 HP left. |

These are individual observations. The trap tests check the messages and resulting state without assuming that damage, drops or summoned enemies are the same on other floors. For Sleep Gas, the visual check aligns the two scrolling lines within the message box before comparing all 27 rows of lettering.

### Rice Ball through Large Mine

**A Large Mine can kill Shiren at 3 HP or less.** With no blast protection, the v2.48 routine at CPU `$4F:4850` divides current HP by four, rounds down and deals the difference as damage. Mesen showed 3 → 0, 4 → 1, 15 → 3 and 40 → 10 HP. On all three surviving runs the Big Rice Ball became a Grilled Rice Ball.

Run `python3.11 tools/test_trap_status.py` for 14 scenarios and 29 reviewed regions under `build/trap-status-*/screens/`. The [Mesen script](tools/tests/trap_status.lua) puts each trap under Shiren on a private copy of Impasse Valley 1F and selects **Trap → Step**. It sets up the HP, level or food needed for each comparison and keeps other actors asleep during the four recovery tests. The [checks](tools/test_trap_status.py) compare the messages with memory, including the world turn counter. The turn counts below include the turn that triggered the trap.

| Trap | Observed effect in v2.48 |
|---|---|
| Rice Ball | Shiren became a rice ball and returned to normal form on turn 10. The rice ball in the bag stayed intact. |
| Spin Plate | Confusion wore off on turn 10. |
| Hunger Trap | Fullness dropped from 100% to 90% immediately, then to 89.9% after the usual turn cost. The maximum stayed at 100%. |
| Mirage Gas | Shiren could see clearly again on turn 25. |
| Trap Maker | On this map 26 empty squares gained traps. The three other traps stayed in place and the trigger disappeared. |
| Falling Rock | At level 1 the game passed bounds of 5 and 9 to the roll and dealt 8 damage. At level 20 it passed 15 and 28 and dealt 23. |
| Spoil Trap | A Big Rice Ball became a Rotten Rice Ball in the same bag slot. A Grilled Rice Ball stayed grilled. Shiren stayed at 4 HP in both tests. |
| Slow Trap | The triggering action took two world turns. Speed returned to normal on world turn 20. |

For the wiki, use the Falling Rock bounds from CPU `$4F:D500`. The lower bound is `5 + floor(level / 2)` and the upper bound is `8 + level`. The minimum of 5 in `ワナ.txt` only applies at level 1.

The English trap name at ID 2802 and its editor label at 3298 now read **Spoil Trap**. The previous name, “Hot Spring,” could suggest healing. Message 221 now says the soaked rice balls turned rotten, matching the item shown in Tools. This edit preserved the text pointers and changed only the three strings and ROM checksum fields.

### Time Bomb through Gamara Switch

**Carrying 200,000 Gitan does not guarantee an Introduction Letter.** In v2.48 the Gamara Switch checks for a letter only on the branch for starting balances of at least 65,536 Gitan (CPU `$47:786D`). After deducting the loss, it compares the low 16 bits of the remaining balance with 12,500 (CPU `$47:7970`). At or above that value it tries to create the letter. This differs from the starting balance rule in `ワナ.txt`.

| Starting Gitan | Gitan left in this replay | Introduction Letter |
|---:|---:|---|
| 65,535 | 16,222 | No drop check |
| 65,536 | 4,063 | No |
| 196,852 | 12,499 | No |
| 196,853 | 12,500 | Dropped and picked up |
| 199,999 | 12,318 | No |
| 200,000 | 12,319 | No |
| 200,704 | 12,511 | Dropped and picked up |

The game uses a random value when calculating the loss. The table shows examples from the same starting journal. In both successful cases Shiren walked northwest to collect the letter. The replay checked the pickup message, the item in the bag and the vacated square. The other three money tests cover 0, 255 and 256 Gitan.

| Trap | Observed effect in Mesen |
|---|---|
| Time Bomb | The fuse started at four. Shiren stayed on the square and took 7 damage on turn four, counting the trigger turn. His Big Rice Ball became grilled. |
| No Pickup | Shiren walked onto a Big Rice Ball. The game refused pickup and left the same item on the floor. |
| Vanish Trap | The menu showed zeroes while Shiren remained level 1 with 15/15 HP. The real numbers returned on turn 100. |
| Monster Trap | Three floor items became three monsters on the same squares. The monster count rose from 9 to 12. |
| Rage Trap | Two sleeping monsters in the room woke and gained auras. A sleeper in another room stayed asleep without an aura. |
| Curse Trap | The only item, a Big Rice Ball, gained the curse marker. Shiren could no longer eat it. |
| Blind Trap | Shiren regained sight on turn 25. CPU `$47:7721` supplies 25 turns for Shiren. The 50 turns listed for him in `ワナ.txt` disagree with both the code and the replay. |

Run `python3.11 tools/test_trap_final.py` for 18 scenarios and 36 reviewed regions in `build/trap-final-*/screens/`. The [fixture](tools/tests/trap_final.lua) selects **Trap → Step** on a private 1F journal. It positions food or sleeping enemies, sets the starting Gitan and keeps enemies asleep during the recovery tests. A separate display check selects the transformed and 10K Road menu branches during Vanish. The [checks](tools/test_trap_final.py) compare text pointers, messages and the resulting game state.

Vanish exposed a clipped **Fullness** denominator and percent sign. The development build narrows the gaps in the normal and alternate stat rows (IDs 366–368, 2416, 2417 and 2424). Both layouts now fit `0/0%`. The pilot retains its original spacing.

### Gyazar through Kimen-Musha

Run `python3.11 tools/test_encounters.py` for 19 Mesen scenarios and 49 reviewed text regions under `build/encounters-*/screens/`. The [checks](tools/test_encounters.py) compare the messages and names with HP, position, status, item slots and turn counters. The family IDs below are hexadecimal.

| Family | Observed interaction in v2.48 |
|---|---|
| 03 Gyazar | A Sealing Staff used one charge and dealt 2 damage. Gyazar went from 35 to 33 HP and kept its abilities. The same staff sealed a Mamul and left its 5 HP intact. |
| 0B Parthenos | A hidden Parthenos two squares east pulled Shiren next to it, then grabbed his legs. A westward step failed. With Anchor on the same Bronze Shield, Shiren resisted the pull and walked west. |
| 0C Kigni Tribe | It killed a wounded Bean Bandit, became Kigni Tribe 2 and went from 40 to 60 HP. Shiren took no damage. |
| 0D Wriggling Honey | All four ranks spawned asleep. Once awake, their Wriggle Dance lowered Shiren from level 10 to 9, 8, 7 and 6 respectively. |
| 0F Nduba | Trying to step onto the disguised item revealed Nduba. Shiren stayed in place with the same bag contents. Nduba attacked immediately for 7 damage. |
| 10 Iron-Head | On a straight line it struck from two squares away. From three squares away it first moved one square closer and attacked on the next turn. |
| 15 Tauros | Its critical hit dealt 9 damage and its next ordinary hit dealt 5. These are individual rolls. |
| 16 Healer Rabbit | Healer Rabbit and Rescue Rabbit healed the Bean Bandit by 25 and 50 HP. Carbuncle and Devil Carbuncle warped it away and gave it an aura. Only Devil Carbuncle also doubled its speed. |
| 17 Kimen-Musha | After a fatal hit the square stayed empty through turn four. On turn five Kimen-Musha returned as Ghost Musha with 4 HP. Shogun returned as Zombie Shogun with 7 HP on the same schedule. Both kept their rank. |

The [fixture](tools/tests/encounters.lua) uses a private suspended 1F journal. It replaces a Kid Tengu at CPU `$C2:00E1`, updates the collision map, wakes the test monster and keeps bystanders asleep. It supplies 60 HP for Shiren, level 10 for the dance tests, an injured Bean Bandit for the Kigni and rabbit tests, and 1 HP for the Musha before the fatal hit. Nduba uses a separate item setup at CPU `$C3:0295` so the game handles the reveal.

For both shield trials the fixture starts Parthenos in the east wall and supplies the same successful pull roll at CPU `$4A:B2A0`. The game handles the Anchor check, movement and grab. The English message calls the hidden attacker “Someone” until it appears. The tests establish individual interactions. Spawn locations and ability frequencies need separate evidence for the wiki.

### Ghost Musha through Impasse Dragon

Run `python3.11 tools/test_monster_actions.py` for 23 Mesen encounters and 53 reviewed text regions under `build/monster-actions-*/screens/`. The [checks](tools/test_monster_actions.py) compare the English messages and names with the actors, occupied squares, damage, room flags and inventory. Family IDs are hexadecimal.

| Family | Observed interaction in v2.48 |
|---|---|
| 18 Ghost Musha | Ghost Musha and Zombie Shogun each possessed an adjacent Bean Bandit. The ghost disappeared and the host became a Bandit with 10 HP, up from 5. |
| 19 Master Chicken X | A hit that left Miracle Chicken at 35 of 105 HP turned it into a 4 HP Chicken. It fled two squares that turn. At 36 HP it stayed in place and attacked twice. This matches the author's one-third threshold for rank four. |
| 1A Chicken | A 4 HP Chicken fell to one unarmed hit. The 200 EXP raised Shiren from level 1 to 6. |
| 1B Dark Owl | Defeating the owl cleared the room's low flag bit at CPU `$7E:C166 + room ID` and removed the blue room outline from the minimap. The same 1 damage against a full-health owl left it at 3 HP with the flag and outline intact. |
| 1C Knife Gator | The four ranks attempted one, two, three and four attacks respectively in a single turn. Shiren dodged Sword Gator's fourth swing. |
| 1D Peetan | Flying Peetan and Hiding Peetan warped away after a hit, then moved two and three squares respectively on the next turn. In separate defeats Shiren collected a Rice Ball from Peetan, a Special Rice Ball from Flying Peetan and a Fusion Pot from Hiding Peetan. The unidentified pot appeared as Fat Pot[3]. These drops are examples. |
| 1E Face-First Warrior | The same unarmed attack dealt 1 damage from the front and all 30 HP from behind. The surviving warrior hit back for 27. |
| 1F Shoebell | Shoebell summoned one rank-one helper. Chopin summoned two rank-four helpers in one fight and three in another. The game placed each helper on a free square. |
| 20 Impasse Dragon | With a Bean Bandit directly behind it and a clear landing square, the dragon jumped over Shiren without dealing damage. With that Bandit out of the way, it stayed in place and hit for 5. |

The [fixture](tools/tests/monster_actions.lua) replaces a Kid Tengu at CPU `$C2:00E1` in a private Impasse Valley 1F journal, sets Shiren to 160 HP and keeps bystanders asleep. It sets positions, adjusts Miracle Chicken's starting HP, gives the owl and Peetans 1 HP for the defeat tests and changes the warrior's facing. The game resolves the hits, transformations, movement and drops.

For the first Shoebell and Chopin calls the fixture supplies a successful decision at CPU `$C2:1A8D`. The game chooses the number, types and positions of helpers. The longer Chopin fight leaves that decision to the game too. For the wiki, keep these observations separate from spawn tables, summon probabilities and the full range of possible drops.

### Spinning Polygon through Teasing Monkey

Run `python3.11 tools/test_monster_moves.py` for 31 Mesen encounters and 78 reviewed text regions under `build/monster-moves-*/screens/`. The [checks](tools/test_monster_moves.py) compare messages, names and item labels with HP, Fullness, turn numbers, positions, floor contents and inventory. Family IDs are hexadecimal.

| Family | Observed interaction in v2.48 |
|---|---|
| 27 Spinning Polygon | Spinning and Dancing Polygon reduced current Fullness by 10 and 30 percentage points. Singing and Twirling Polygon reduced the maximum from 100% to 95% and 90% respectively. Current Fullness dropped to the new cap in both cases. The test samples the spell separately from the turn's normal 0.1 point cost. |
| 29 Soldier Ant | From two squares away Soldier Ant and Ant Captain closed the gap on turn one and attacked on turn two. General Ant and Marshal Ant moved and attacked on turn one. Their speed was double that of the first two ranks. |
| 2A Karakuroid | On turn one it set an Unequip Trap under itself. It moved two squares on turn four and set a second Unequip Trap on turn seven. Both remained on the floor. Each tile held `$F6` (trap index 22, text ID 2806). This is one sequence of trap choices. |
| 2B Dremlas | With clear space behind Shiren, the four ranks dealt 5, 10, 15 and 20 damage and knocked him back 0, 1, 2 and 3 squares respectively. His Big Rice Ball landed one square beyond his final position in every trial, even when Shiren stayed put. |
| 2C Haboon | From three squares away it approached one square per turn, then hit on turn three for 5 damage. The Striker and Monkey trials below start at the same distance. |
| CA Lantern Puffer | The glow reduced both current and maximum HP by 2, 4, 6 and 8 at ranks one through four. The revised English message (2522) keeps the amount and the name on one line so the glow and HP loss fit in the same box. |
| CB Umbrella Tanuki | With a Sealing Staff or Fusion Pot in the bag, Umbrella took only the staff and Parasol only the pot. Drummer and Ponpoko took either. The stolen item landed under the Tanuki. It retained three of four uses at ranks one through three and none at rank four. A Todo Shield protected the four-charge staff against Ponpoko. With a Bronze Shield the staff landed on the floor with zero charges. |
| CD Sneak Striker | It approached on turn one and left a one-square gap on turn two. When Shiren stepped into that gap it attacked for 9 damage. |
| CE Teasing Monkey | It retreated across the room and entered the passage. When Shiren approached it stepped back into the room. In a separate trial it fled diagonally after an adjacent hit and reached a passage on the next turn. |

The [fixture](tools/tests/monster_moves.lua) replaces a Kid Tengu at CPU `$C2:00E1` in a private Impasse Valley 1F journal, updates the collision map, wakes the test monster, keeps bystanders asleep and starts Shiren at 200 HP. It supplies a successful special attack roll at CPU `$C2:17A9` for Dremlas. The game chooses where Shiren and his food land. The Tanuki trials use generated items and normal shield equipment commands. The two theft messages show the pot's original size. The floor item carries the reduced value. These trials establish the effects on the tested items and leave their frequency open.

In the development ROM the only changes since the previous build are the line break replaced by a space at file offset `0x5CB9C4` and the checksum pair at file offsets `0x40FFDC–0x40FFDF`. The text bank boundaries are unchanged. All four initial SRAM states passed in Mesen, bsnes, bsnes 2014 Accuracy and Snes9x. The Mesen menu and suspend/resume checks passed too.

### Staring Snake through Keyaki

Run `python3.11 tools/test_monster_final.py` for 27 Mesen encounters and 34 reviewed text regions under `build/monster-final-*/screens/`. The [checks](tools/test_monster_final.py) compare messages and substitutions with damage, positions, terrain, sleep flags and companion stats. Family IDs are hexadecimal.

| Family | Observed interaction in v2.48 |
|---|---|
| CF Staring Snake | The four beams dealt 10, 15, 20 and 25 damage. From 11 squares away in the same room, Staring Snake fired immediately and knocked Shiren back 10 squares along a clear row. Terrain limited displacement in the shorter trials. |
| D0 Pochi | Marking the spot disabled the Bean Bandit's special moves and reduced its defense from 15 to zero. It kept all 200 test HP. The Seal result (312) spans two message boxes after the marking announcement (3122). Both pages are checked. |
| D2 Rat Lackey | Its alarm cleared all five natural sleep flags on the test floor, including sleepers in two distant rooms. The separate timed Sleep counters stayed at 138 during the alarm. The code at CPU `$4A:B480` calls `$C2:8015` to wake the floor. |
| D3 Crow Tengu | With Match Cave's route ID 21, it went straight across a waterway tile (`$B0`). With route ID 10 it went around. CPU `$4E:5A80` skips the waterway exception on route 10. |
| D4 Chintala | On route 21 it went around the same tile, reached Shiren on turn two and attacked on turn three for 1 damage. On open ground Giant Chintala also attacked on turn three, for 29. These are individual damage rolls. |
| D5 Rushing Boar | Charges dealt 10, 20, 30 and 40 damage. At 10 squares Rushing Boar charged on turn one. At 11 squares it first walked one square closer and charged on turn two. Shiren stayed put. |
| D6 Chicken | The companion's glare set the Bean Bandit's Mirage timer to 10. It ticked down to 9 with the target's turn. The English message says the Bandit got scared. The Chicken that flees after a transformation is [family 1A](#ghost-musha-through-impasse-dragon). |
| D7 Tanmomo | Three hits and a miss raised current HP from 12 to 20 and attack from 11 to 15. Maximum HP stayed at 12. Starting at 99 current HP and 49 attack, two attempts left both capped at 100 and 50. |
| D9 Keyaki | Talking to Keyaki displayed the full two-line warning to take care. The game selected ID 3115 through dialogue 1673. |

**Tanmomo in the wiki.** The author's enemy notes describe a maximum HP increase. At CPU `$47:3617` the game adds 1 to attack and then 2 to **current HP** at `$7E:85F1 + actor`, leaving the maximum at `$7E:8605 + actor` untouched. Growth happens before the accuracy check. Keep the distinction when explaining how Tanmomo can exceed its starting maximum.

**Companion dialogue.** Pochi, Chicken and Tanmomo switch to their low-health lines at one quarter of maximum HP, rounded down. The tests compare 15 and 16 of 60 HP, 21 and 22 of 85, and 10 and 11 of 40 respectively. The routines start at CPU `$49:4200`, `$49:4240` and `$49:4280`. Keyaki's routine at `$49:42C0` goes straight to its line.

The [fixture](tools/tests/monster_final.lua) replaces a Kid Tengu in a private Impasse Valley 1F journal. Range checks use an open row already on the floor. The movement trials supply the terrain byte and route ID. The companion fights activate Match Cave's stat adjustment and behavior, place a durable Bean Bandit next to the companion and select successful special moves for Pochi and Chicken. Only the cap test supplies Tanmomo's starting HP and attack. The tests establish individual interactions. They do not measure encounter or recruitment rates.

### Theft and item changes

Run `python3.11 tools/test_abilities.py` for 47 Mesen encounters and 236 reviewed regions in `build/abilities-*/screens/`. The [fixture](tools/tests/abilities.lua) reopens a private 1F journal. At CPU `$C2:00E1` it replaces one Kid Tengu with the requested monster near Shiren and corrects the collision map before play. It supplies items at CPU `$C3:0295`. The fixture supplies attack rolls for the three [higher Armor tests](#disarming-and-the-grip-bracer) and the [Daikon tests](#daikon-throws-and-protection). Some [Gaze tests](#gaze-hypnosis) also supply rolls. The game handles item changes and generates the messages. These tests do not establish where each monster normally appears.

| Encounter | English message and game state |
|---|---|
| Theftodo | Shiren equips a Bronze Shield while carrying an Identify Scroll. ID 43 pauses after “Theftodo stole from Shiren!” and then names the lost scroll. Its item slot moves from the bag to the fleeing monster. |
| Theftodo with Todo Shield | With the same inputs the monster watches three times (ID 174). The scroll stays in the bag and the thief stays beside Shiren. |
| Gamara | The fixture starts Gamara awake and gives Shiren 1,000 Gitan. ID 43 reports 976 Gitan lost. The monster carries 976 and the status bar updates to 24. |
| Nigiri Shifter | ID 267 names the Identify Scroll. The same bag slot now holds a Big Rice Ball. |
| Item Wrecker | ID 268 reports the scroll turning into a Weed. Shiren can drink it and the bag empties. |
| Pot Wrecker | ID 269 uses the unidentified Holding Pot name **Smooth Pot**. The free space count drops from 4 to 0. Another Weed hits Shiren for 1 damage. The pot still holds exactly four Weeds. |

The tests check live text pointers, message order, inventory slots, held items and the list inside the pot. The two thefts use different actor and item arguments for the same message. Compare `theft/loss.png` and `gitan/loss.png`. The balance updates after the loss message, as shown in `gitan/balance.png`.

### Curses and rust

Eight of the encounters in `tools/test_abilities.py` check equipment effects in 53 screen regions. Each starts with a +2 shield or a bracer and a +2 shield. The fixture moves one generated floor item into the bag when a second item is needed. It identifies the bracer type in the private save. Shiren equips each item through **Tools**. The tests check the curse flag, signed upgrade, identification and first two seals as well as the English text.

| Encounter | Observed result |
|---|---|
| Norojo | A skull marks the Bronze Shield+2. **Remove** fails, ID 13 names the cursed shield and the equipment marker stays in the inventory. |
| Norojo with a Purify Scroll | Reading the scroll consumes it and clears the curse. Norojo then curses the same shield again. Check the item state after ID 2397 and before the second ID 2398. |
| Norojo with a Blessing Bracer | ID 212 names Norojo and reports the block. Both equipped items stay free of curses. |
| Midoro | Three slime attacks take a Bronze Shield from +2 through +1 and 0 to −1. The same attacks leave a Leather Shield at +2. Its built-in Leather and Gold seals stay intact. |
| Midoro with a Rustproof Bracer | ID 215 reports the block. The Bronze Shield keeps +2 without gaining a seal. |
| Midoro and Odoro after a Chrome Scroll | Chrome adds Gold to a Bronze Shield. Midoro cannot rust it. Odoro removes Gold first. A later attack drops the shield to +1. |

The shield keeps its fusion flag after losing Gold. Verify the actual seal slot and upgrade separately. In `build/abilities-*/screens/`, compare `chrome/seal.png` with `strip/seal.png` and `strip/after.png`. The latter two show the seal description inserted into ID 2513 and the resulting shield in the bag.

### Disarming and the Grip Bracer

Eight encounters in `tools/test_abilities.py` add 42 reviewed regions. The tests check the bag, the four equipped slots at CPU addresses `$7E:8970–8973` and the entire floor item map starting at `$7E:9EDF`. The dropped item must occupy exactly one tile, with its original slot, type, flags, amount, identification and first two seals intact.

- **Wood Armor** knocks the Bronze Shield+2 from (20, 17) to (15, 17) in this replay. Shiren walks five steps left to recover it. ID 22 reports the drop and ID 28 the pickup. The shield keeps its +2 and stays unequipped until Shiren equips it again. Compare `disarm/recovered.png` and `disarm/after.png` in `build/abilities-*/screens/`.
- **Cursed shield.** Wood Armor can knock off a cursed Bronze Shield+2. Recovery preserves the curse. The skull appears in both messages and in `stuck/recovered.png`.
- **Grip.** With a Rustproof Bracer alone, Wood Armor knocks the shield onto (15, 16). With a Grip Bracer or a Rustproof Bracer carrying Grip in its second slot, ID 2381 reports protection and both items stay equipped. All three runs use the same natural attack roll. The fixture supplies the second seal directly. The [fusion tests](#identification-and-fusion) cover the actual pot mechanics.
- **Higher levels.** Chrome Armor disarms a Katana+2, Titanium Armor a Rustproof Bracer and Metal Armor a stack of 17 Wood Arrows. Each fixture supplies one equipped item and a random byte of `$3F` at CPU `$C2:1C78`, just before the game checks against `$40`. The game selects the slot and landing tile. The tests establish that these items can be targeted, without measuring how frequently the monsters choose them.

In v2.48, CPU `$C2:1C84` calls `$4E:C7C0` to check protection. The routine at `$4E:F4E0` checks the equipped bracer for seal `$22` (Grip). If unprotected, `$4E:AB00` selects a slot and passes the item to `$C2:1CA0` for removal. The single drop message also appears for other items that land on the ground.

### Daikon throws and protection

The original thirteen Daikon encounters in `tools/test_abilities.py` check 66 screen regions. The [Gaze replay](#gaze-hypnosis) adds a fourteenth to check the Clear Mind Bracer against frenzy. The tests follow HP, Power, status counters, movement, equipment and dropped items in work RAM. The control runs use a Rustproof Bracer. The following results are from a private first-floor journal in Mesen.

| Monster | Direct hit | Protection and misses |
|---|---|---|
| Monster Daikon | A Poison Herb takes 5 HP and 1 Power and sets the slowdown counter to 20. | The Antidote Shield and Drainproof Bracer each prevent the Power loss. Shiren still loses HP and slows down. With a Misfire Bracer the herb lands at his feet. |
| Dizzy Daikon | Shiren gets confused for five turns. ID 103 reports recovery. | The Clear Mind Bracer blocks confusion (ID 216). A missed throw leaves a Confusion Herb. |
| Sleepy Daikon | Shiren sleeps through three turns and wakes up (ID 109). | The Alert Bracer keeps him awake (ID 2380). A missed throw leaves a Sleep Herb. |
| Frenzy Daikon | Shiren loses control (ID 256). His frenzy counter starts at 15. He walks two squares and attacks without input. The counterattack defeats him. | The Clear Mind Bracer blocks frenzy (ID 2381). A missed throw leaves a Kigni Tribe Seed. |

All five missed throws go through **Floor → Take**. The tests check the item name and confirm that the same slot moves from the floor to the bag. With Misfire equipped, both the ordinary Poison Herb projectile and Dizzy Daikon's special attack miss. The second skips the hit roll entirely.

The fixture wakes the Daikon and supplies its first attack roll at CPU `$C2:6DA3`. Monster Daikon uses the normal projectile routine at `$C3:3396`. For the higher levels the game checks Misfire at `$4E:4708` before rolling. The tests supply `$5F` and `$60` on opposite sides of the threshold at `$4E:4716`. The game applies the effects, chooses the dropped item and formats the messages. These runs do not measure encounter or hit rates.

The English Antidote Shield description, Antidote seal and ID 187 now describe the protection against Power loss. The Misfire Bracer description covers incoming and outgoing throws. Rebuilding with the previous wording reproduced the Speech Seed build. Only IDs 187, 1351, 1383 and 1529 changed, along with the pointers, bank threshold and checksum.

On the Daikon build the 59 extra bytes moved the last bank split. In separate Mesen runs the Dungeon tab displayed ID 3948 across the boundary from CPU `$5C:FFF2` into bank `$5D` and ID 3951 at `$5D:000B`. IDs 3949 and 3950 are blank. The [restaurant replay](#land-of-the-sun-and-story-captions) still passes across the first boundary. All 16 boot cases, 46 unit tests, 110 seal effects, 219 item descriptions and 229 spell inputs passed.

### Gaze hypnosis

The Echo Shield reflects hypnosis and confuses the caster. It worked against Gaze, Super Gaze, Hyper Gaze and Ultra Gaze in Mesen. A Bronze Shield with the Echo seal also reflected a Gaze cast. With the Clear Mind Bracer equipped, the game blocks hypnosis before checking the shield. Even with both items equipped, Gaze stays clearheaded and Shiren sees “Your bracer protected you!” The same bracer blocks Frenzy Daikon's seed.

Eleven Gaze encounters and the extra Daikon encounter add 47 reviewed regions. In the four unprotected encounters Shiren wore a Bronze Shield +2. Each successful cast took control for one action.

| Replay | What Shiren did | Result |
|---|---|---|
| `gaze` | Attacked straight ahead | Gaze lost 2 HP. |
| `gaze_chain` | Removed his shield, then read an Identify Scroll on the next cast | The scroll was spent on the unequipped shield. The shield stayed in the bag at +2. |
| `gaze_herb` | Drank a Poison Herb | The herb disappeared. Shiren lost 5 HP and 1 Power and slowed down. |
| `gaze_staff` | Waved an unidentified Sealing Staff | Both the bag and the message called it Silver Staff. Charges fell from four to three and Gaze's special ability was sealed. |

The Bronze and Echo Shield controls both drew 76 at CPU `$C2:240C`, below the hack's `$55` threshold. The two-item defense test supplies `$54` after Shiren equips the shield. The bracer check at CPU `$4F:42A0` precedes cast message 47 and the Echo check at `$4E:E200`. On reflection the caster's confusion counter at `$7E:86B9` plus its actor index starts at 10 and falls to 9. Shiren's hypnosis flag at `$7E:89B3` stays clear.

For the three inventory tests the fixture sets one bit in the first action roll at CPU `$46:7614`. Only the herb and staff tests also steer the bag slot. The game chooses both slots in the two-cast replay and handles every item effect. ID 303 contains control commands only. These tests exercise specific outcomes without measuring their frequency.

The item descriptions and seal text now mention hypnosis and the bracer's protection against rage. Restoring the previous wording reproduced the Daikon build. Only IDs 1354, 1390, 1519 and 2445 changed, along with the pointers, bank thresholds and checksum. On the Gaze build the extra 53 bytes moved both bank boundaries. The [restaurant replay](#land-of-the-sun-and-story-captions) checks the first. For the second, a separate Mesen run supplied ID 3945 to the Dungeon tab and displayed it across CPU `$5C:FFF1` into bank `$5D`. The regular menu replay displayed ID 3946 at `$5D:000F`.

### Skeleton Mage spells

The Echo Shield reflected every staff spell tested in Mesen, including the speed boost. The swap spell still traded Shiren's position with the caster's. Reversing the two targets gives the same result.

Run `python3.11 tools/test_mages.py` for 42 encounters and 45 reviewed regions under `build/mages-*/screens/`. The test reads the four rows of eight pointers at CPU `$C3:4C00` (ROM file offset `0x034C00`). The game rerolls zero entries. The 21 occupied slots lead to 18 distinct handlers. Each test compares a Bronze Shield +2 with an Echo Shield +2 in the same private first-floor journal.

| Caster | Spells in slot order | Examples from the paired runs |
|---|---|---|
| Skeleton Mage | Haste, blowback, swap, warp | Haste set the target's double-speed counter to 10. Blowback moved the target and dealt 5 damage. |
| Skeleton Wizard | Confusion, warp with paralysis, paralysis, damage, transformation | Shiren turned into a Mamul. With Echo, the Wizard turned into a Kid Tengu instead. The damage spell defeated Shiren at 15 HP in the Bronze run and left the Wizard at 7 of 29 HP in the Echo run. |
| Skeleton Sage | Lose one level, sleep, slow, Bufoo, seal, decoy | The Sage dropped to Wizard when its level drain bounced back. Decoy confused Shiren directly. On reflection the Sage took Shiren's appearance and became the decoy. |
| Skeleton Warlock | Confusion, Bufoo, seal, blindness, quarter HP, lose three levels | Quarter HP took Shiren from 15 to 3 or the Warlock from 70 to 17. Level drain took Shiren from level 5 to 2 or the Warlock from level 4 to 1. |

Bufoo turned Shiren into a rice ball and set his transformation timer to 10. A reflected cast left meat on the caster's tile. The test checks the meat's family and level for both Sage and Warlock. The staff itself appears under its unidentified name, Willow Staff, in this journal. Many casts have no second line, so the replay also checks both characters' positions, HP, levels, appearances and status flags.

The [fixture](tools/tests/abilities.lua) supplies the attack roll at CPU `$C2:6A9F` and the slot roll at `$C3:1F10`. It starts Shiren at level 5 for the two drain pairs. The game determines the target and applies the effect. At CPU `$C3:1F26` the first two direct-page bytes hold target and source. Echo reverses them from 19 and 16 to 16 and 19. These tests measure outcomes for selected rolls. They do not estimate spell frequencies.

ID 153 now reads “Blinded!” because either character can lose sight. ID 302 uses “leveled down!” for both one and three levels. ID 301 still names the new form on the next page. Rebuilding with the previous wording reproduced the Gaze build. The two messages, text pointers and checksum account for the entire difference. On the Skeleton Mage build the text shrank by five bytes. Both split IDs stayed the same. The [restaurant dialogue](#land-of-the-sun-and-story-captions) crossed the first boundary. In Mesen the Dungeon tab rendered a supplied ID 3945 from CPU `$5C:FFEC` across the second boundary and the regular ID 3946 at `$5D:000A`.

### Hermit spells

A Hermit's first cast stops natural HP recovery. Look under **Other → Info → Status** for **Sapped** and the remaining turns. Each repeat cast adds 1 HP of damage per turn up to 5. If fewer than 15 turns remain, another cast brings the timer back to 15. Otherwise the countdown continues.

The Echo Shield prevents Sapped and deals half the caster's current HP in damage, rounded up. The paired runs check two consecutive reflections against each level.

| Hermit | First cast without Echo | Starting HP | HP after one reflection | HP after two |
|---|---:|---:|---:|---:|
| Mist | 15 turns | 30 | 15 | 7 |
| Fog | 20 turns | 45 | 22 | 11 |
| Haze | 25 turns | 55 | 27 | 13 |
| Smog | 30 turns | 95 | 47 | 23 |

The **Healing Bracer** still heals before the ongoing damage. At 100 maximum HP Shiren gained 3 HP each turn from the bracer. At the damage cap he lost 5 immediately afterwards. The **Cure seal** on a Bronze Shield cleared Sapped on the next turn, even though the Status tab initially displayed Smog Hermit's full 30 turns.

A Medical Herb restored 25 HP and left the countdown running. A Healing Herb restored the missing 39 HP and cured Sapped. A Fresh Peach cleared it without restoring HP. The game groups peaches with herbs under **Drink**. Both cures displayed ID 2744. Natural expiry resumed healing without a message.

Run `python3.11 tools/test_hermits.py` for 15 Mesen encounters and 51 reviewed regions in `build/hermits-*/screens/`. The [fixture](tools/tests/abilities.lua) starts Shiren at 60 of 100 HP, puts bystanders to sleep and supplies the attack roll at CPU `$C2:6B38`. For single casts it puts the caster to sleep after the spell lands. The game processes equipment, damage, time and item use. The tests follow the duration and damage bytes at CPU `$7E:89B4–89B5` and read HP before each turn's loss at CPU `$C2:2EE8`.

ID 48 calls it a life-sapping spell. The Sapped label at ID 4007 includes 14 pixels of padding to align its turn count. Rebuilding with the previous wording reproduced the Skeleton Mage build. Only these two entries, pointers and checksum changed. The extra seven bytes left both split IDs unchanged. The [restaurant replay](#land-of-the-sun-and-story-captions) crossed the first boundary. The Dungeon tab rendered a supplied ID 3945 across the second boundary from CPU `$5C:FFF1` and the regular ID 3946 at `$5D:000F`.

### Dragon fire

Dragon, Sky Dragon, Arch Dragon and Abyss Dragon each dealt 30 fire damage on the test floor. **Return** sends the full 30 back to the attacker. Shiren still takes the hit, so **Scales** is useful even with Return.

| Equipment | Active Scales | HP lost per breath |
|---|---:|---:|
| Bronze Shield | 0 | 30 |
| Dragon Shield or Bronze Shield with Scales | 1 | 15 |
| Dragon Killer with Dragon Shield, or two Scales on Bronze | 2 | 3 |
| Three Scales on Bronze | 3 | 1 |

The pair's resonance sets bit `$80` at CPU `$7E:89A3`. At CPU `$4F:491A` the game counts the pair bonus as an extra Scales. The divisors at ROM file offset `0x4EE160` start at 16, 32, 128 and 255. For these breaths the result is 30 × 16 divided by the divisor, rounded down. The Bronze Shield with two Scales and Return cost Shiren 3 HP and the Dragon 30. With Return alone, two breaths defeated the 60 HP Dragon. The game awarded 1,000 EXP and raised Shiren to level 11.

**Flame Priest** melee attacks use a different calculation. One or two Scales on a Bronze Shield reduced a factor from 141 to 70 before the final damage calculation at the same roll. Shiren lost 6 instead of 14 HP against level 1 and 24 instead of 50 against level 4. With the Dragon Shield he lost 6 and 22 HP respectively. Return never triggered on these melee hits.

Run `python3.11 tools/test_dragons.py` for 38 Mesen encounters and 45 reviewed regions in `build/dragons-*/screens/`. The [fixture](tools/tests/abilities.lua) starts Shiren at 100 HP, places a Dragon two tiles away or a Flame Priest next to him, and supplies fused seals for the Bronze Shield cases. It steers the attack roll for Arch and Abyss Dragons and for the two lower Dragons after equipping the pair. The game handles equipment, damage, retaliation and experience. The replay checks the seal count, both HP totals, Return's target and damage at CPU `$47:DA00`, and the order and addresses of the English messages.

Rebuilding with the previous wording reproduced the Hermit build. Only IDs 1352, 1386, 2995 and 3130 changed, plus pointers and checksum. The extra 11 bytes kept both bank split IDs in place. The restaurant scene crossed the first boundary. The Dungeon tab displayed a supplied ID 3945 across the second boundary from CPU `$5C:FFFC` and the normal ID 3946 at `$5D:001A`.

### Tank shells

The **Mine Nabari Shield** halves damage from Tank shells. Equip a **Katana** with it to reduce each 20 HP hit to 2 HP. That pair sets bit 0 at CPU `$7E:89A4`, which counts as an extra Blast seal. On a Bronze Shield, zero, one, two and three Blast seals gave the same progression of 20, 10, 2 and 1 HP lost per shot. For one or more seals, the game multiplies the damage by 16 and divides by 32, 128 or 255, rounding down. The divisors start at ROM file offset `0x4EE2A1`.

| Tank | Starting HP | Shots in the tested turn | HP left after Return |
|---|---:|---:|---:|
| Old Man Tank | 30 | 1 | 10 |
| Stubborn Tank | 40 | 1 | 20 |
| Obstinate Tank | 45 | 2 | 5 |
| Cranky Tank | 55 | 3 | 0 |

**Return** sent 20 damage back on each hit, even with two Blast seals. Cranky Tank's third shot defeated it, awarding 3,100 EXP and raising Shiren to level 16. The Katana tests also produced a second damage line without Return. The explosion hit another nearby actor for 20 while Shiren took 2. Only Return triggered “Your shield hit … back!”

Run `python3.11 tools/test_tanks.py` for 36 Mesen encounters and 46 reviewed regions in `build/tanks-*/screens/`. The [fixture](tools/tests/abilities.lua) places each Tank two tiles away and supplies fused seals for the Bronze Shield trials. Only the Katana cases steer the firing roll at CPU `$C2:6C44` after the second equip. Old Man Tank needs one additional wait there. The replay checks each target and incoming damage at CPU `$C2:1F89`, active Blast count at `$4F:48B9`, damage after reduction at `$C2:1F99`, Return at `$47:DA00`, both HP totals, equipment and the English message sequence.

Restoring the old descriptions reproduced the Dragon build. Only entries 1357 and 1394, pointers, the second bank threshold and the checksum changed. The extra 31 bytes moved the second split from ID 3946 to 3945. The `--menus` replay now opens the Dungeon tab three times. It displays the usual ID 3946 at CPU `$5D:0039`, then supplies ID 3944 at `$5C:FFD6` across the bank boundary and ID 3945 at `$5D:001B`. The [restaurant scene](#land-of-the-sun-and-story-captions) still crosses the first boundary.

### Bandit arrows

**A missed Bomb Arrow can hurt more than a direct hit.** With a Blast seal a direct hit cost Shiren 10 HP. With two it cost 2 HP. When the Misfire Bracer made the same arrow miss, it exploded at his feet for 20 HP in both cases. Return still dealt 20 damage to the thrower. The Bomb Arrow and Misfire Bracer descriptions now warn about missed shots.

Bean Bandit walked closer from five tiles away and attacked in melee from the adjacent tile. The three higher ranks walked closer at six tiles and could throw from five. Each rank has four choices in the table at ROM file offset `0x4EC6F0`. The replay exercises each slot, including duplicates.

| Thrower | Slot 0 | Slot 1 | Slot 2 | Slot 3 |
|---|---|---|---|---|
| Bandit | Wood | Wood | Iron | Silver |
| Bandit Boss | Iron | Iron | Bomb | Poison |
| Bandit Chief | Bomb | Bomb | Poison | Poison |

Poison Arrows reduced Power from 8 to 7. The Antidote Shield, a fused Antidote seal and the Drainproof Bracer each prevented that loss. Shiren still took the hit. ID 187 now keeps the shield name and “guarded Power!” together on the second line below the damage.

With Misfire equipped, Wood, Iron and Poison Arrows landed at Shiren's feet. **Floor → Take** moved the same item slot into the bag with a count of one. A missed Silver Arrow left no item there. The development build uses ID 1185 to display quantities as **1x Wood Arrows** and **17x Wood Arrows**. The pilot retains its original spacing. The name tests check the updated counter after resuming both pilot and development journals.

Run `python3.11 tools/test_bandits.py` for 47 Mesen encounters and 74 reviewed regions in `build/bandits-*/screens/`. The [fixture](tools/tests/abilities.lua) supplies 127 and 128 at CPU `$C2:6A9F` to exercise the movement and throw branches, then sets the low two bits of the choice at `$4E:C6A6`. The game checks the distance, generates the projectile and determines the outcome. Direct Bomb Arrow hits go through `$4F:5080`. Misses take the landing path at `$47:8300` and skip the Blast count at `$4F:48B9`. With both a shield and a bracer equipped, the explosion also caught a nearby monster. The tests distinguish that hit from Return by checking the damage targets and both combatants' HP.

Restoring the Tank wording reproduced the previous build. Only IDs 187, 1185, 1378 and 1529, pointers and the checksum changed. The extra nine bytes left both split IDs unchanged. The [restaurant replay](#land-of-the-sun-and-story-captions) crossed the first boundary. The Dungeon tab showed IDs 3944, 3945 and 3946 from CPU `$5C:FFDF`, `$5D:0024` and `$5D:0042`.

### Bowya and Kid Tank

**Arrow hits now leave room for damage on the same page.** ID 190 puts the arrow and target names on one line. The replay checks “Poison Arrows hit Drummer Tanuki!” with a 99-pixel target name and damage below. Other thrown items still use ID 20, which allows a longer item name.

| Rank | Bowya family | Arrow | Kid Tank family | Arrow |
|---|---|---|---|---|
| 1 | Bowya | Wood | Kid Tank | Iron |
| 2 | Cross-Bowya | Iron | Mini Tank | Silver |
| 3 | Bowya X | Silver | Kid Tank X | Bomb |
| 4 | Bowya 4 | Bomb | Kid Tank 3 | Poison |

The fourth Kid Tank rank keeps the Japanese name's number. The two families start one arrow type apart.

- **Wood, Iron and Poison** dropped at Shiren's feet on a miss. **Floor → Take** moved the same one-arrow stack into the bag. After **Equip**, pressing **L** fired it and cleared the equipped slot. A second press displayed “No arrows equipped.” The Wood and Iron descriptions mention recovery.
- **Silver** passed through Shiren and hit a Bean Bandit behind him. Iron stopped at Shiren. Bowya X left the Bandit with 3 HP. Mini Tank defeated it and became Old Man Tank. A missed Silver Arrow never reached the item landing routine. Its description now explains that it pierces and vanishes.
- **Bomb** dealt 20, 10, 2 or 1 damage per direct hit with zero, one, two or three Blast seals. In these encounters Kid Tank X fired twice on direct hits. A miss exploded once for 20 damage. Return defeated either attacker on the first hit.
- **Poison** lowered Power by one. The Antidote Shield, its fused seal and the Drainproof Bracer each prevented the loss.

Run `python3.11 tools/test_archers.py` for 46 encounters and 111 reviewed regions in `build/archers-*/screens/`. The [Mesen fixture](tools/tests/abilities.lua) supplies attack rolls at CPU `$C2:6A9F` and `$C2:6C25`. At `$C2:28B8` it tests rolls 111 and 112 against the game's threshold of 112. It leaves the roll alone when Misfire sets the threshold to zero. The game selects the projectile and resolves each target. The width test substitutes only the target's display name.

Restoring the previous wording reproduced the Bandit build. Only text IDs 190 and 1375–1377, pointers and checksum changed. Removing nine bytes kept both split IDs intact. The [restaurant replay](#land-of-the-sun-and-story-captions) and Dungeon tab crossed the two boundaries. IDs 3944, 3945 and 3946 resolved to CPU `$5C:FFD6`, `$5D:001B` and `$5D:0039`.

### Debuta rock throws

**The Gitan Shield spends your last coins even if you have too little for the damage reduction.** Against the same Debugon rock, Shiren took 40 damage with 0, 1 or 99 Gitan and finished with zero in each case. Starting with 100 or 1,000 Gitan, he paid 100 and took 30 damage. Starting with 65,536 left 65,436. The shield description and seal now warn about the shortfall.

| Monster | Throw roll out of 256 | Maximum range in tiles |
|---|---|---|
| Debuta | 0–95 | 2 |
| Debucho | 0–63 | 4 |
| Debuton | 0–63 | 6 |
| Debugon | 0–63 | 8 |

All four threw from the maximum range, including from one row above Shiren. Each could throw over a sleeping Bean Bandit without hurting it. One tile farther away, the throw failed the range check. Adjacent monsters used a normal attack. The throw and range tables start at ROM file offsets `0x4EA880` and `0x4EA888`, indexed by rank starting at one.

- **Hits and misses.** The game plays the rock animation and reports damage with ID 8. A miss uses ID 2421 with the thrower's name and leaves nothing at Shiren's feet. Misfire skips the accuracy roll entirely. A Reflex Shield or a fused Dodge seal still allowed a hit at roll 95.
- **Damage.** A Debugon rock cost 43 HP with a Bronze Shield +2. Adding Blast, Return, Dodge or Counter individually left that result unchanged. Neither Return nor Counter damaged the thrower. With a Berserk Bracer and no shield, the hit cost 98 HP against 49 in the control encounter.
- **Counter.** The Battle Counter struck back against all four adjacent attackers. With one through four Counter seals on a Bronze Shield, the same 36-damage melee hit returned 12, 28, 52 and 72 damage. The seal and item descriptions now explain the range and stacking. ID 2511 names the attacker above the damage amount.
- **Gitan.** The routine at CPU `$4A:4680` subtracts 100 from the three-byte balance. On success it deducts one quarter of the incoming damage, rounded down. On a shortfall it clears the balance. A fused Gitan seal reduced a 43-damage hit to 33 with 100 Gitan. With 99 Gitan Shiren took all 43 damage.

Run `python3.11 tools/test_rocks.py` for 56 private Mesen encounters and 64 reviewed regions in `build/rocks-*/screens/`. The [fixture](tools/tests/abilities.lua) supplies the last successful and first unsuccessful throw rolls at CPU `$C2:6AE9` and tests accuracy rolls 95 and 96 at `$4E:4690`. The replay checks both HP totals, the balance, projectile coordinates, message arguments and rendered results. Damage examples use the test floor's equipment and random seed.

Restoring the earlier wording reproduced the archer build. Only IDs 1353, 1388, 1398 and 2977, their associated pointer changes, the first bank threshold and checksum changed. The extra 26 bytes moved the first split to ID 1906. The [restaurant replay](#land-of-the-sun-and-story-captions) now includes ID 1905. In the Dungeon tab, IDs 3944, 3945 and 3946 resolved to CPU `$5C:FFF0`, `$5D:0035` and `$5D:0053`.

### Gitan Club and Toss

**The Gitan Club charges for a hit. A miss is free.** The first hit with 99 Gitan spent all 99 and did the same 14 damage as an empty wallet. With 100 Gitan the same hit did 21 damage. With 199 Gitan the first hit did 21 and the second took the remaining 99 without boosting damage. The high-balance test took 65,536 down to 65,336 in two hits. A second Gitan seal left the cost and bonus unchanged.

**Toss works on six families.** The author's notes also list the Bean Bandit family. No rank of that family has seal 24 in the fifteen rows at ROM file offsets `0x4BE000–0x4BEEFF`. All four Bandit ranks took identical damage with and without Toss. All four ranks of Bowya, Debuta, Monster Daikon, Old Man Tank, Kid Tank and Moraby took the bonus. These controls compare two attacks with the same Katana +6 against each rank.

| Toss seals | First hit on Debuta | Second hit on Debuta |
|---|---:|---:|
| 0 | 14 | 13 |
| 1 | 21 | 19 |
| 2 | 42 | 39 |
| 3 | 70 | 65 |
| 4 or 5 | 126 | 117 |

The Gitan routine at CPU `$4E:6880` adds half the damage, rounded down, after a full payment. The family check at `$4E:6000` then uses the factor table at `$4E:6230`. With one of each seal, 14 became 21 and then 31. Reversing the slots gave the same result. The [player guide](FUSION.md#gitan-and-toss) covers the costs, families and stacking. The [fusion tests](#identification-and-fusion) verify how to obtain both seals and recover them after restarting.

Run `python3.11 tools/test_weapons.py` for 176 encounters and 376 reviewed regions under `build/weapons-*/screens/`. The [fixture](tools/tests/weapons.lua) sets Power to 30, sets target HP for two hits or an Urchin explosion and supplies an accuracy roll of 119 or 120 at CPU `$C2:28B8`. Mesen records the damage before and after each bonus, the actual HP loss, all three money bytes, the equipped slot and the rendered messages.

Restoring the previous wording reproduced the Debuta build. Only IDs 1573, 2952 and 2957, pointers, the second bank threshold and checksum changed. The extra 33 bytes kept the [restaurant boundary](#land-of-the-sun-and-story-captions) at ID 1906 and moved the second split to ID 3944. The Dungeon replay showed ID 3943 crossing from CPU `$5C:FFEF` into the next bank. IDs 3944, 3945 and 3946 resolved to `$5D:0011`, `$5D:0056` and `$5D:0074`.

### Combining weapon seals

**Each matching slot counts once.** A second copy of a matching seal counts just as much as a different matching seal. Reversing the three seals left the damage unchanged. Adding Dragon and Mage to Toss gave only the Toss bonus against these two targets.

| First hit with Katana+6 | Monster Daikon | Old Man Tank |
|---|---:|---:|
| No match | 12 | 8 |
| One match | 18 | 12 |
| Any two different matches | 36 | 24 |
| All three matches | 60 | 40 |
| All three plus another Toss | 108 | 72 |
| All three plus a paid Gitan seal | 90 | 60 |

Daikons match Ghost, Toss and Plant. Old Man Tanks match Bomb, Iron and Toss. Against a Tank the second paid hit went from 7 to 10 to 50, confirming that Gitan rounds down before the three matches apply. Pumkorepkin took 108 instead of 12 with four different seals. The [guide](FUSION.md#combining-weapon-seals) reads each family column at ROM file offsets `0x4BE000–0x4BEEFF` and lists all nine families with multiple matches.

The combat fixture equips a Katana+6 with preset seals. Each rank gets two swings with all matching seals and two with a plain Katana. The tests compare base damage, the factor at CPU `$4E:603E`, damage at `$4E:60A0`, actual HP and rendered messages. Invisible Ether Devils use **Someone** (ID 643). Separate [Fusion Pot runs](#identification-and-fusion) use normal controller input to combine Ghost with Plant or Toss and check both seals after a restart.

**Urchins keep their weaknesses when they stop.** The author labels family `$D8` as the stopped form. Creating it directly gave only the Eye bonus. Starting with family `$CC` at 80/120 HP instead, the first hit left 45–55 HP across the four ranks. Each turned orange and the second hit used the corresponding `$D8` name, but the actor remained `$CC`. Eye, Bomb and Aqua still gave 5× damage. The second hit triggered an explosion that took Shiren from 15 HP to 3. The replay checks both paths separately.

These checks use the unchanged Gitan Club development build. They add tests and player guidance without changing gameplay, ROM text or the save format.

### Sleep and Daze on swords

**One seal gives a 6.25% chance on a hit.** The author's notes use 31 as the denominator. At CPU `$4A:7190` and `$4A:71D0` the game masks the roll with `$1F` and accepts values strictly below the threshold. That gives 32 possible values from 0 to 31. The [Fusion Pot guide](FUSION.md#sleep-and-daze-on-swords) reads the thresholds at ROM file offsets `0x4ED320` and `0x4ED360`. For one through eight copies of either seal they are 2, 4, 8, 12, 16, 24, 32 and 32. Seven copies passed even on roll 31.

**Both effects can land on one swing.** Sleep (weapon seal 28) gets its roll before Daze (29), even with Daze in the first slot. A miss skips both checks. With both effects active, Mesen showed “Mamul fell asleep.” and “Mamul got confused!” together. The game sets the sleep and confusion counters to 4 and 11. After the hit resolves, 3 and 10 turns remain. Both count down while the Mamul sleeps. A successful repeat resets only that effect, even if its original duration was longer. When neither roll succeeded on a second hit, 2 and 9 turns remained.

**Dotanuki resonance adds two copies.** Equipping the Alert Bracer set the high nibble at CPU `$7E:89A5` to `$50` for Sleep. The Clear Mind Bracer set it to `$30` for Daze. The pair alone passed on 3 and failed on 4. Adding one matching seal raised the threshold to 8 and five raised it to 32. The equipment menu and message 2386 confirm the pair in both cases.

Run `python3.11 tools/test_weapon_status.py` for 46 Sleep and Daze encounters and 91 reviewed regions under `build/weapon-status-*/screens/`. The [fixture](tools/tests/weapons.lua) supplies an eight-slot sword for the stacking tests, puts a Mamul beside Shiren and clears its setup sleep before combat. It controls attack accuracy and the low five bits of each status roll after the game calls its random number generator. Tests check both sides of each reachable cutoff, equipment, damage, text pointers, messages and timers. One test starts with longer counters of 8 and 16. A separate replay waits for natural expiry. The [Fusion Pot tests](#identification-and-fusion) verify the individual herb recipes through a restart. The shared sword and shield descriptions at IDs 2981 and 2982 remain accurate for these sword tests. The ROM and save format are unchanged.

### Sleep and Daze on shields

**An arrow can trigger both seals when the shooter is next to Shiren.** Bowya's Wood Arrow and Kid Tank's Iron Arrow each took 1 HP at distances of one and five tiles. Only the point-blank hits reached the seal rolls. At CPU `$4F:4A10` the game requires a distance of exactly one tile. A rock thrown from eight tiles away failed that check. Dragon breath and a Tank shell from two tiles away skipped the check entirely.

Debugon's first swing missed and triggered neither seal. Its second swing took 36 HP and could trigger both, even diagonally. A Flame Priest's adjacent attack also qualified. The shield checks Sleep (23) before Daze (24) regardless of slot order. The attacker's counters start at 3 and 10. The [Fusion Pot guide](FUSION.md#sleep-and-daze-on-shields) uses the same chances for shields and swords. The shield tables at ROM file offsets `0x4EE4A0` and `0x4EE4E0` match the sword tables. Each seal starts at 2 in 32 and reaches 32 in 32 with seven copies.

Run `python3.11 tools/test_shield_status.py` for 41 Sleep and Daze encounters and 98 reviewed regions under `build/shield-status-*/screens/`. The [fixture](tools/tests/abilities.lua) supplies a Bronze Shield+2 with eight slots and sets the low five bits after each native status roll. It checks the cutoffs for one through eight copies and the separate rolls for mixed seals. The shared English descriptions at IDs 2981 and 2982 still fit. These tests leave the ROM and save format unchanged.

### Blind and Mirage on swords

**Mirage can make the target flee.** The Japanese seal description (ID 2984) refers to illusions and its combat message (ID 53) reports fear. The English “Mamul got scared!” appeared as the Mamul moved from (21, 17) to (22, 16), away from Shiren at (20, 17). In the same room Blind alone left it on the adjacent tile. Both English seal descriptions appeared in Info after fusing a Katana+6 with each herb separately, saving, resuming and recovering the sword.

Blind (weapon seal 30) rolls before Mirage (31) even if Mirage occupies the first slot. A miss skips both. CPU `$4A:7210` and `$4A:7250` compare the low five bits of separate random draws against the tables at ROM file offsets `0x4ED3A0` and `0x4ED3E0`. One through eight copies give thresholds of 3, 6, 10, 16, 24, 32, 32 and 32. The [Fusion Pot guide](FUSION.md#blind-and-mirage-on-swords) reads both tables and checks the comparisons.

On a double success the counters start at 16 and 11. After the Mamul acts they read 15 and 10. Waiting until both expired showed five turns of blindness left when Mirage ended. A fresh success replaced a longer or shorter timer. A failed roll let that timer count down normally. One synthetic test set Mirage to `$FF` before the swing. CPU `$4E:9C00` preserved that value even though the combat message appeared.

The second part of `python3.11 tools/test_weapon_status.py` checks 39 encounters and 66 reviewed regions under `build/vision-*/screens/`. The fixture sets the low five bits after each native roll to test the last success and first failure at each reachable cutoff. The two new Fusion Pot routes add 30 regions. No ROM or save format changes were needed.

### Blind and Mirage on shields

**One empty tile is enough to prevent both effects.** Bowya's Wood Arrow and Kid Tank's Iron Arrow each dealt 1 HP at distances of one, two and five tiles. Only the adjacent shots reached the rolls. A thrown rock failed the distance check at eight tiles. Dragon breath and a Tank shell skipped it entirely. A Flame Priest's adjacent strike qualified.

Debugon missed on its first swing and took 36 HP from Shiren on the second, both straight on and diagonally. Only the hit triggered the checks. Blind (shield seal 25) rolled before Mirage (26) even in reversed slots. Both could land together. The counters started at 15 and 10 and read 14 and 9 after the messages. When Shiren waited, Debugon backed away one tile, even while blind. The counters then read 13 and 8.

The [Fusion Pot guide](FUSION.md#blind-and-mirage-on-shields) checks that the shield tables at ROM file offsets `0x4EE520` and `0x4EE560` match the sword tables. CPU `$4F:4B90` and `$4F:4BD0` compare five-bit rolls with the thresholds. One copy gives 3 in 32. Six through eight copies passed even on roll 31. Two separate Fusion Pot tests confirmed that a Bronze Shield+2 retained its upgrade and the new seal through a restart. Info showed the same English descriptions as the sword at IDs 2983 and 2984.

The second part of `python3.11 tools/test_shield_status.py` checks 44 Mesen encounters and 105 reviewed regions under `build/shield-vision-*/screens/`. The [fixture](tools/tests/abilities.lua) supplies eight slots for the stacking tests and controls the low five bits after each native roll. The two recipes use the game's normal shield capacity and add 30 regions. The ROM and save format are unchanged.

### Seal and Slow on swords

**Seal stops special moves.** When the Seal roll failed, Bowya shot a Wood Arrow at point-blank range. On success, Bowya used an ordinary melee attack instead. Both attacks dealt 2 HP. A sealed Mamul could still counter immediately and tried to attack on each of the next 12 turns.

**Slow changes when the foe acts.** A slowed Mamul skipped the immediate counterattack and attacked on waits 1, 3, 5, 7, 9 and 11. The same pattern held with both effects active. The game checks Slow (weapon seal 34, message 3111) before Seal (33, message 312) in either slot order. The combined message continues on the next page. A miss skips both checks.

These effects change the monster's ability flag and speed directly. For actor index `i`, the bytes are at CPU `$7E:8781+i` and `$7E:876D+i`. Neither reverted during 12 single-turn waits. Two other monsters' sleep counters confirmed the turn count. In controlled tests starting at speed 2, Seal and Slow each brought speed down to 1. Starting at speed 0, both left it there. Slow still displayed its message at speed 0.

**Four copies of Seal give 50%.** The author's notes list 15 in 31. The v2.48 Seal table at ROM file offset `0x4ED460` gives 16 and CPU `$4A:72D0` uses a five-bit roll. Roll 15 passed and 16 failed. Slow uses ROM file offset `0x4ED4A0` and CPU `$4A:7310`. The [Fusion Pot guide](FUSION.md#seal-and-slow-on-swords) reads the tables separately. Six copies guarantee Seal and seven guarantee Slow on a hit.

Dotanuki with the Blessing Bracer set the high nibble at CPU `$7E:89A5` to `$20`. CPU `$47:DB40` adds two Seal copies. With no added seals, roll 5 passed and 6 failed. With one, 9 passed and 10 failed. With four or eight, even 31 passed.

Run `python3.11 tools/test_seal_slow.py` for 49 Mesen encounters and 91 reviewed regions in `build/seal-slow-*/screens/`. The [fixture](tools/tests/weapons.lua) controls hit accuracy and the low five bits of the native effect rolls. Three [Fusion Pot tests](#identification-and-fusion) check the recovered Katana+6 and Info after a restart. In this journal the Sealing Staff appeared as Silver Staff and the Slow Staff as Pine Staff. The development ROM and save format are unchanged.

### Seal and Slow on shields

**The v2.48 shield rates reverse the sword rates.** The author's notes give the same odds for both equipment types. For the English wiki use the [shield table](FUSION.md#seal-and-slow-on-shields) generated from the ROM. The game checks Slow before Seal regardless of slot order. Both can trigger on a single hit.

| Shield effect | Seal number | ROM file offset | CPU comparison | One copy | Four copies | Guaranteed on a qualifying hit |
|---|---:|---|---|---:|---:|---:|
| Seal | 28 | `0x4EE5E0` | `$4F:4C50` | 2/32 | 12/32 | 7 copies |
| Slow | 29 | `0x4EE620` | `$4F:4C90` | 3/32 | 16/32 | 6 copies |

With four copies of each, setting both five-bit rolls to 12 triggered Slow alone. In reverse slot order, rolls of 15 for Slow and 11 for Seal triggered both. Seal also cleared the attacker's target to `$FF` before calling CPU `$C2:835D`.

**The first arrow still hits.** Bowya's Wood Arrow and Kid Tank's Iron Arrow each took 1 HP. Only shots from an adjacent tile reached the rolls. Shots from two and five tiles away skipped them. A diagonal melee hit qualified. Debugon's missed swing, a distant rock, Dragon breath and a Tank shell triggered neither effect.

After a point-blank hit, Shiren waited twice. The fixture set subsequent effect rolls to 31 to isolate the original hit. A sleeping bystander's timer confirmed both turns.

| Effect on the shooter | Bowya | Kid Tank |
|---|---|---|
| Seal | Two melee attacks | Two melee attacks |
| Slow | Skipped a turn, then shot a Wood Arrow | Shot an Iron Arrow, then backed away one tile |
| Both | Skipped a turn, then attacked in melee | Two melee attacks |

Kid Tank started at speed 2. Slow reduced it to 1 and Seal left that value intact. Bowya started at 1 and dropped to 0. These tests control the archers' shot selection and accuracy when those checks run. The game handles the turn order and the change to melee.

The third part of `python3.11 tools/test_shield_status.py` checks 51 Mesen encounters and 133 reviewed regions under `build/shield-bind-*/screens/`. The [fixture](tools/tests/abilities.lua) supplies eight slots for stacking tests. Three separate [Fusion Pot routes](#identification-and-fusion) use normal capacity and verify the recovered Bronze Shield+2 and English Info after a restart. They add 45 regions. The development ROM and save format are unchanged.

### Hex on swords and shields

**Hex can trigger several ailments on one hit.** Sword seal 40 and shield seal 35 share ID 2962. It now reads “[Hex] May cause multiple ailments.” The line fits in 183 of the 210 available pixels. The sword and shield Info windows and the Unseal Scroll message show the full line. Compared with the Gitan Club build, only 23 bytes within ID 2962 and four checksum bytes changed. The text still occupies 124,916 bytes with bank splits at IDs 1906 and 3944.

**Hex makes an extra roll for each missing effect.** The author's notes give the single-copy chance. In the ordinary equipment cases tested here, the routines starting at CPU `$47:ED00` and `$47:EE00` first test bit 0 of a fresh random byte when there are no dedicated copies. A clear bit skips the effect. With a set bit the game checks for Hex, then uses the one-copy threshold on a separate five-bit roll. The [Fusion Pot guide](FUSION.md#hex-on-swords-and-shields) gives the resulting chances out of 64. These are calculated from the code and checked at the roll boundaries in Mesen.

**One, two and eight copies of Hex gave identical thresholds.** The presence checks at CPU `$4E:D640` and `$4E:E780` look for a single matching slot. A dedicated seal bypasses the extra roll for its effect. For example, two Sleep seals and one Daze seal with Hex gave full thresholds of 4 and 2 out of 32. The other four effects still went through Hex.

The game checks Sleep, Daze, Blind, Mirage, Slow and Seal in that order. When all six landed, the Mamul got confused and then lost its confusion as Seal cleared it at CPU `$4A:8800`. A Daze and Seal test reproduced that result on its own. The other timers and the lowered speed survived Seal. The combat message spans four pages when all six land.

Run `python3.11 tools/test_hex.py` for 54 encounters and 114 combat regions under `build/hex-*/screens/`. The [fixture](tools/tests/hex.lua) gives Shiren a Katana+6 or Bronze Shield+2 and sets up a Mamul on the next tile. It controls accuracy, then sets only the tested bits after native RNG calls. One case per equipment type leaves all status rolls untouched. The tests check the rolls, resulting state after each handler, damage, messages and English lookups. They also cover missed attacks and equipment without Hex. Capture each effect page 48 frames after advancing it. At 36 frames, the text can still be scrolling by one or two pixels. The revised build passed all 16 boot cases and the Mesen suspend, resume and menu checks.

### Equipment seals

FD2FSMB v2.48 supports **up to eight seal slots** per item. The older English game's 12-seal test uses a different layout. CPU code at `$C4:A019` reads the eight seal numbers from work RAM starting at `$7E:8F0C` plus the item slot, with a stride of `0x80`. Bit `0x20` at `$7E:8C0C` plus the same slot marks fused equipment. The Info header shows **Seals (built-in + added) / capacity**. Weapons and shields also show the base stat, upgrade limit and growth.

| Equipment | Description table (ROM file offset) | Named seals |
|---|---|---:|
| Weapons | `0x4B0000` | 48 |
| Shields | `0x4B0080` | 42 |
| Bracers | `0x4B0100` | 35 |

The 125 named entries share 110 text IDs in `text/seals.json`. Seal value zero uses empty ID 2946. Weapon slot value 49 points to the line break at ID 2971. Both stay unchanged. Keep each complete label and effect on one line within 210 pixels. The game also inserts that entire line into messages about gaining or losing a seal. Give it a line of its own.

`tools/test_seals.py` uses private Mesen saves. It supplies equipment at item creation and sets the eight slots for each test. The bracer fixture marks its type identified in the temporary save. Tests compare the actual item and seal lookups and 28 reviewed screen regions, including the [cracked bracer](#cracked-bracer-label) inventory and Info windows. The 17 full Info windows cover all named entries. Three further controller sequences equip a **Hiken Kaburasutegi+25**, remove Return from a Divine Shield and remove Hex from a Divine Sword with an **Unseal Scroll**. Removing the last seal must leave the first seven in order, with an empty last slot and the updated count in Info. These fixtures cover display and removal. The [fusion replay](#identification-and-fusion) checks transfers with seals generated by the game. The [curses and rust tests](#curses-and-rust) cover selected combat effects. Other seals and console behavior still need separate checks.

### Hiding Pot through Todo Pot

Run `python3.11 tools/test_pot_effects.py` for 19 Mesen scenarios and 62 reviewed regions under `build/pot-effects-*/screens/`. The [fixture](tools/tests/pot_effects.lua) supplies an identified pot and a sealed Katana on a private Impasse Valley 1F journal. It keeps bystanders asleep and places stairs for the floor changes. The [checks](tools/test_pot_effects.py) compare messages, text lookups, item links and game state with the English screens.

| Item name ID | Pot | Result in v2.48 |
|---|---|---|
| 945 | Hiding | **Put In** consumed the pot. An adjacent Mamul walked away and Shiren stayed in place for 20 turns at full HP. In the control the Mamul attacked for 1 damage. |
| 946 | Dividing | Four free slots became two. The copy kept the Katana's +3, identification and first seal. With only one slot free the pot stored just the original. |
| 947 | Strengthening | A +3 Katana stayed +3 on insertion and became +4 on 2F. A +5 Katana stayed at its cap. |
| 949 | Back | One push restored HP from 3 to 15 and Power from 2 to 8, cleared Blind and left three uses. |
| 951 | Weakening | On 2F a +3 Katana lost all three upgrades. A test Katana set above its normal cap at +7 fell to +4. |
| 952 | Hand Trap | Inserting the sword started a 100-turn timer. Changing floors freed Shiren early and left the sword inside. See the exceptions below. |
| 953 | Bottomless | The Katana vanished and **See** showed **Empty**. Free space still fell from four to three. |
| 954 | Monster | Pushing a four-use pot consumed it. Three Bean Bandits and a Mamul appeared around Shiren and immediately attacked, dropping HP from 15 to 7. |
| 955 | Transform | The sword became 19 Silver Arrows in this replay. The result depends on the random draw. |
| 957 | Todo | The Katana on the square ahead moved into the pot. An empty square gave “Couldn't steal anything.” Both attempts spent one use. |

**Hand Trap exceptions.** Inserting an item into the last free slot filled the pot and left Shiren free (2746). With space remaining, inserting a Drain Buster unequipped a normal Katana and trapped Shiren (2747). A cursed Katana stayed equipped and blocked the trap (2749). On the same floor the timer had one turn left at turn 99. The release message (2748) appeared on turn 100 and the inventory opened again.

**Floor changes.** CPU `$C3:32EC` visits pot contents. The routines at CPU `$C3:332D` and `$C3:335B` check categories 3, 5 and 7 (weapons, shields and staves). Strengthening checks the item's cap at CPU `$4F:7BC0`. Weakening calls the decrement routine three times. The replays exercise the weapon case.

The ten revised Info descriptions use the same total space. Compared with the previous development build, changes are confined to the checksum, pointers within the pot descriptions and the text between IDs 1540 and 1552. Both bank splits remain at IDs 1906 and 3944.

### Gaibara Pot through Surprise Pot

Run `python3.11 tools/test_pot_final.py` for 20 Mesen scenarios and 64 reviewed screen regions under `build/pot-final-*/screens/`. The [fixture](tools/tests/pot_final.lua) supplies a four-slot pot and a test item on private copies of an Impasse Valley 1F journal. The [checks](tools/test_pot_final.py) compare the menu and message text with inventory slots, item flags, floor objects, HP and attack values.

| Item name ID | Pot | Result in v2.48 |
|---|---|---|
| 958, 959 | Gaibara and Stupid-looking | Both stored a sealed +3 Katana. Breaking each pot against a wall left the original sword on the floor with its upgrade and seal intact. |
| 960 | Unbreakable | The pot bounced away without a break message. Both the pot and its contents disappeared. CPU `$C3:31AF` plays the animation and then calls the item deletion routine at CPU `$C3:06F4`. |
| 961 | Stress Relief | Hitting the same wall two squares ahead broke the pot and dropped the sword. Shiren took 7 damage at 15 HP. |
| 963 | Blessing | A cursed Katana became blessed. The +3 and seal stayed intact. A Blank Scroll remained unchanged. |
| 964 | Curse | A blessed Katana became cursed. The pot accepted a Blank Scroll, Purify Scroll and Blessing Bracer without cursing them. |
| 965 | Healing | Consumed the Katana and restored 13 HP at 2 of 15 HP. At full HP the sword still vanished and no healing message appeared. **See** showed **Empty** in both cases. |
| 966 | Water | **Put In** draws or splashes water. The number in brackets shows free space. The four-slot pot read [4] when empty and [0] after filling. |
| 967 | Surprise | **Put In** said the pot was full and left the sword in the bag. Breaking it dropped four items in both replays. One also released three Mamuls and a Bean Bandit. |

**Water Pot.** Facing a water tile (`$B0`) failed to fill the pot on Impasse Valley's route 10. The same tile filled it after the fixture substituted Match Cave's route ID 21. CPU `$4F:8900` rejects route 10 before checking terrain. Each splash used one unit. One destroyed a trap. Another cut a Minion of Death's attack from 9 to 1. A wounded Gyazar recovered from 2 to 35 HP. Its attack rose from 17 to 34 immediately, then returned to 17 by the later sample with HP still at 35.

**Surprise Pot.** The first replay used the journal's normal random draw. The second selected the monster branch at CPU `$4A:619A`, leaving the game to choose and place the monsters and items. The routine skips monsters on one of four rolls and otherwise requests three to six. CPU `$47:8192` requests two to five items from the weighted table at CPU `$47:81E0`. Check the floor separately from item generation because the monster replay also created an item outside that table.

**English build.** The nine revised descriptions keep the text size and split IDs 1906 and 3944 unchanged. Compared with the preceding build, only the checksum, text within IDs 1553–1562 and pointers within that group changed.

### Identification and fusion

Run `python3.11 tools/test_fusion.py` for 518 reviewed regions across 78 private Mesen processes, including [staff charges and mixed recipes](#staff-charges-and-mixed-recipes) and [conditional recipes](#blessings-curses-and-full-seal-slots). Each route starts from the same suspended 1F journal. At CPU `$C3:0295` the fixture substitutes item types and starting amounts for the starting item and nearby drops. The game assigns aliases, seal slots and identification flags. The conditional tests also supply starting blessings and curses.

- **Identify Scroll.** Read the scroll and select the yellow **Platinum Bracer**. Messages 26, 98 and 16 show the scroll, alias and real name in order. The scroll disappears and **Clumsiness Bracer** appears in white. Its identification flags, name and Info text survive a restart.
- **ID Pot.** Put the same unknown bracer into **Rough Pot[4]**. The pot remains unidentified as **Rough Pot[3]**. Choose **See** to read **Clumsiness Bracer** inside. This route ends on 1F.
- **Fusion Pot.** Put the two items into **Fat Pot[4]** one at a time. Each insertion consumes one space. **See** shows one green item in **Fat Pot[2]**. The first item determines the result in each pair below.

| First item | Second item | Recovered item | Seals in Info order |
|---|---|---|---|
| Dragon Killer+2 | Exorcist Sickle+3 | Dragon Killer+5 | Dragon, Ghost |
| Exorcist Sickle+3 | Dragon Killer+2 | Exorcist Sickle+5 | Ghost, Dragon |
| Katana+3 | Gitan Club+3 | Katana+6 | Gitan |
| Katana+6 | Piercing Bracer | Katana+6 | Toss |
| Katana+6 | Misfire Bracer | Katana+6 | Toss |
| Katana+6 | Sleep Herb | Katana+6 | Sleep |
| Katana+6 | Confusion Herb | Katana+6 | Daze |
| Katana+6 | Blindness Herb | Katana+6 | Blind |
| Katana+6 | Delusion Herb | Katana+6 | Mirage |
| Katana+6 | Sealing Staff[4] | Katana+6 | Seal |
| Katana+6 | Poison Herb | Katana+6 | Slow |
| Katana+6 | Slow Staff[4] | Katana+6 | Slow |
| Exorcist Sickle+6 | Weed | Exorcist Sickle+6 | Ghost, Plant |
| Exorcist Sickle+6 | Misfire Bracer | Exorcist Sickle+6 | Ghost, Toss |
| Leather Shield+2 | Dragon Shield+3 | Leather Shield+5 | Leather, Gold, Scales |
| Bronze Shield+2 | Blindness Herb | Bronze Shield+2 | Blind |
| Bronze Shield+2 | Delusion Herb | Bronze Shield+2 | Mirage |
| Bronze Shield+2 | Sealing Staff[4] | Bronze Shield+2 | Seal |
| Bronze Shield+2 | Poison Herb | Bronze Shield+2 | Slow |
| Bronze Shield+2 | Slow Staff[4] | Bronze Shield+2 | Slow |
| Healing Bracer | Rustproof Bracer | Healing Bracer | Heal, Coat |

The Healing and Rustproof Bracers appear as **Amethyst Bracer** and **Garnet Bracer** before fusion. Here the Rustproof Bracer rolls an extra Wish seal. Coat fills the Healing Bracer's second and last slot, leaving no room for Wish.

Except for the ID Pot test, the fixture places a stair beside Shiren on 1F. Controller input takes the stairs and suspends before the first turn on 2F. A fresh Mesen process loads that save with no item or map edits. For the eleven pairs above it opens the pot, throws it against a wall, collects the equipment and opens **Info**. The tests check the item record, all eight seal slots, text pointers and rendered names. See `build/fusion-*/screens/*_resume/info.png` for the recovered items.

### Staff charges and mixed recipes

Gaibara's lesson at text ID 1721 refers players to the accompanying notes. [The English Fusion Pot guide](FUSION.md) lists 178 ordered entries, including separate rows when both orders work. Run `python3.11 tools/fusion_guide.py` to regenerate it from the verified Japanese v2.48 build, `text/items.tsv`, `text/seals.json` and `text/bestiary.tsv`. This writes only the guide. Unit tests check the three recipe tables and weapon weaknesses against the English build and flag stale names or results.

Each table has five 256-byte arrays for the base, allowed base states, donor, allowed donor states and result. The state masks use bits 0, 1 and 2 for ordinary, cursed and blessed respectively. The game checks ordinary fusion before the following tables, in order.

| ROM file offset | Entries | Rule | Example verified in Mesen |
|---|---:|---|---|
| `0x4D9000` | 31 | Specific pair gives a new item | Item Map Scroll and Monster Map Scroll made a Light Scroll. |
| `0x4D9500` | 18 | Base category and specific donor give a new item | Lightning Staff and Poison Herb made a Slow Staff. |
| `0x4D9A00` | 129 | Equipment category and specific donor add a seal | Dragon Killer+2 and Tunnel Staff kept Dragon and added Dig. |

The two replacement recipes put the result in the second item's slot and free the first slot. The seal recipe keeps the first item and its upgrade. Reversing the sword and staff leaves two separate items. Both items remain linked after restart, just as they do for two different staffs. These tests cover examples from each table. The next section covers selected status conditions. Many rare recipes still need gameplay checks.

The matching pair of Lightning Staffs appears as two yellow **Birch Staff** entries. Four and six charges combine into **Birch Staff[10]**. The count becomes visible while the alias remains. After a restart, Shiren breaks the pot, picks up the staff and selects **Wave**. The message reports 20 damage and the bag shows **Birch Staff[9]**. A separate boundary test starts with 95 and 8 charges and shows **Birch Staff[99]** both before and after a restart. See `build/fusion-*/screens/staff_resume/` for the images.

### Blessings, curses and full seal slots

Nine more routes compare ingredients and results before and after suspending on 2F. Each starts with the same 1F journal. The fixture sets the curse bit (`0x40`) or blessing bit (`0x80`) in work RAM at CPU `$7E:8C0C` plus the item slot before pickup. These flags share a byte with the seal capacity and fusion bit. The recipe tables use [different masks](#staff-charges-and-mixed-recipes). The restart process only sends controller input.

| First item | Second item | Result in **See** |
|---|---|---|
| Medical Herb | Blessed Life Herb | Revival Herb |
| Medical Herb | Ordinary Life Herb | Both herbs |
| Cursed Gather Scroll | Cursed Rewind Scroll | Genocide Scroll |
| Cursed Gather Scroll | Ordinary Rewind Scroll | Both scrolls, with the curse still on Gather |
| Cursed Haven Scroll | Blessed Forgetful Herb | Blank Scroll |
| Ordinary Haven Scroll | Blessed Forgetful Herb | Rewind Scroll |
| Healing Bracer | Blessed Trap Scroll | Healing Bracer with Heal and Trapper |
| Healing Bracer | Ordinary Trap Scroll | Both items, with the bracer still unidentified |
| Healing Bracer with Heal and Alert | Blessed Trap Scroll | Both items, with the scroll still blessed |

The Haven Scroll comparison checks the priority of a specific recipe over a category recipe. The inventory shows a skull for a curse and a bell for a blessing (bitmap commands 40 and 42). Insertion messages use text IDs 3117 and 3118. The new comparisons include the tile just to the left of each item name.

For the full bracer the fixture moves a generated Sleep Herb into the bag. Shiren inserts the bracer, the herb and the blessed scroll in order. The game adds Alert to the second and last slot. The scroll uses another space in the pot and stays separate. After restart Shiren breaks the pot and picks up both items. **Info** still shows Heal and Alert. Compare `full_resume/recovered.png`, `full_resume/info.png` and `trap_seal_resume/info.png` in `build/fusion-*/screens/`. [The player guide](FUSION.md) explains both outcomes.

The High Scores build reached 1,195 reviewed regions with [trap modification](#trap-modification). The [Speech Seed replay](#speech-seed-jokes), [disarming tests](#disarming-and-the-grip-bracer) and [Daikon tests](#daikon-throws-and-protection) brought the count to 1,386. The [Gaze tests](#gaze-hypnosis) and one additional restaurant dialogue screen brought the count to 1,434. The [Skeleton Mage replay](#skeleton-mage-spells) brought the count to 1,479. The [Hermit replay](#hermit-spells) brought the count to 1,530. The [Dragon replay](#dragon-fire) brought the count to 1,575. The [Tank replay](#tank-shells) and two additional Dungeon descriptions brought the count to 1,623. The original [Bandit replay](#bandit-arrows) brought the count to 1,713. Single-line hits removed 16 redundant pages. The 111 [archer regions](#bowya-and-kid-tank) brought the total to 1,808. The [Debuta replay](#debuta-rock-throws) and Toshio's farewell brought the total to 1,873. The [weapon tests](#gitan-club-and-toss) add 168 regions, the three new fusion recipes add 45 and the extra Dungeon description brings the total to 2,087. The [combined seal tests](#combining-weapon-seals) add 208 regions and the two Exorcist Sickle recipes add 30, for 2,325 regions. The [Sleep and Daze tests](#sleep-and-daze-on-swords) add 91 combat regions and 30 Fusion Pot regions, for 2,446 regions. The [shield tests](#sleep-and-daze-on-shields) add 98, for 2,544 regions. The [Blind and Mirage tests](#blind-and-mirage-on-swords) add 66 combat regions and 30 Fusion Pot regions, for 2,640 regions. [Blind and Mirage on shields](#blind-and-mirage-on-shields) add 105 combat regions and 30 Fusion Pot regions, for 2,775 regions. [Seal and Slow on swords](#seal-and-slow-on-swords) add 91 combat regions and 45 Fusion Pot regions, for 2,911 regions. [Seal and Slow on shields](#seal-and-slow-on-shields) add 133 combat regions and 45 Fusion Pot regions, for 3,089 regions. [Hex](#hex-on-swords-and-shields) adds 114 combat regions and three Unseal Scroll regions, for 3,206 regions. The [Valley Inn sign](#clear-records-at-valley-inn) adds 29, for 3,235 regions. The [results replay](#victories-and-defeats) adds 84, for 3,319 regions. [Kron’s Blessing](#krons-blessing-at-valley-inn) adds 43, for 3,362 regions. The Final Problem replay adds 15 and the full-board timer check adds two, for 3,379 regions. The [Scroll Cave replay](#scroll-cave-rescue-and-rewards) adds 41, for 3,420 regions. The [Food God Shrine replay](#food-god-shrine-rescue-and-rewards) adds 45, for 3,465 regions. The [Impasse Valley replay](#impasse-valley-and-the-golden-condor) adds 18, for 3,483 regions. The [blessing gameplay tests](#krons-blessing-at-valley-inn) add 29, for 3,512 regions. The [guest replay](#valley-inn-guest-and-unranked-dungeons) adds 110, for 3,622 regions. The [unranked clear tests](#unranked-victories-and-completion-marks) add 107, for 3,729 regions. [Fei's puzzles](#solving-feis-puzzles) add 21, for 3,750 regions. The [trap effect tests](#pitfall-through-summon-trap) add 36, for 3,786 regions. The [Rice Ball through Large Mine tests](#rice-ball-through-large-mine) add 29, for 3,815 regions. The [Time Bomb through Gamara Switch tests](#time-bomb-through-gamara-switch) add 36, for 3,851 regions. The [Gyazar through Kimen-Musha tests](#gyazar-through-kimen-musha) add 49, for 3,900 regions. The [Ghost Musha through Impasse Dragon tests](#ghost-musha-through-impasse-dragon) add 53, for 3,953 regions. The [Spinning Polygon through Teasing Monkey tests](#spinning-polygon-through-teasing-monkey) add 78, for 4,031 regions. The [Staring Snake through Keyaki tests](#staring-snake-through-keyaki) add 34, for 4,065 regions. The [Hiding through Todo tests](#hiding-pot-through-todo-pot) add 62, for 4,127 regions. The [Gaibara through Surprise tests](#gaibara-pot-through-surprise-pot) add 64, for 4,191 regions. The [Bigpot through Massacre tests](#bigpot-through-massacre) add 47, for 4,238 regions. The [Detonate through Slippery tests](#detonate-through-slippery) add 59, for 4,297 regions. The [Time Bomb through Introduction Letter tests](#time-bomb-through-introduction-letter) add 36, for 4,333 regions. The [final English review](#final-english-review) adds three shopping tip screens and three item return screens, for **4,339 reviewed regions**. These results cover emulation only.

### Bigpot through Massacre

Run `python3.11 tools/test_scroll_effects.py` for 16 Mesen scenarios and 47 reviewed regions under `build/scroll-effects-*/screens/`. The [fixture](tools/tests/scroll_effects.lua) supplies ordinary identified scrolls on private copies of the Impasse Valley journal. It selects **Read** with controller input. The [checks](tools/test_scroll_effects.py) compare the English messages with the inventory, floor, combat and status changes. The [Blank Scroll tests](#blank-scrolls) cover spell entry separately.

| Item name ID | Scroll | Result in v2.48 |
|---|---|---|
| 853 | Bigpot | Empty Holding Pots grew from 4 to 5 slots and from 9 to 10. At 10 the scroll was consumed with no gain. Message 18 now shows “Max capacity +1.” or “Max capacity +0.” |
| 854 | Airslash | Two Mamuls in the room took 41 and 33 damage at level 1. At level 20 the same rolls dealt 51 and 43. The author's notes specify a bonus of half Shiren's level. The seven monsters in other rooms kept their HP. |
| 855 | Lockjaw | On 1F, **Eat** failed and the Big Rice Ball stayed in the bag. After climbing to 2F Shiren ate the same rice ball. |
| 856 | Rewind | After entering 2F the fixture reduced HP from 15 to 5 and added 47 Gitan. Reading returned Shiren to the 2F starting position with 15 HP and zero Gitan. The Holding Pot remained and the scroll was gone. |
| 857 | Trap | The three existing traps stayed in place and the scroll added 27 on this floor. |
| 858 | Crisis | All three runs healed Shiren from 5 to 15 HP. With zero Gitan he also received 7,030 Gitan in this replay. With 80 Gitan and an empty stomach, Fullness returned to 100%. With 80 Gitan and reduced Power, Power rose from 1 to 8. |
| 859 | Fastfoe | All nine monsters on the floor went from normal to double speed, including those sleeping outside the room. The adjacent Mamul attacked twice on the first turn. |
| 860 | Slumber | Only the Mamul in the room gained Sleep and double speed. It had 20 ticks of Sleep left after the reading turn. It woke and attacked twice on turn 22. |
| 861 | Powerup | The next melee hit on the Mamul dealt 5 damage. In the matching control Shiren read Lockjaw and dealt 3. These are individual hits. |
| 862 | Massacre | The 100 HP Mamul in the room disappeared and Shiren gained 2 EXP. The eight monsters outside the room kept their HP. |

**English build.** Eight Info descriptions and the Bigpot result message changed. Trap and Massacre already described the observed effects. The development image kept the same text size and bank split IDs 1906 and 3944. The only changed menu reference is the reviewed Powerup Info window. All ten **Scribe** hints still fit.

### Detonate through Slippery

Run `python3.11 tools/test_scroll_actions.py` for 20 Mesen scenarios and 59 reviewed regions under `build/scroll-actions-*/screens/`. The [fixture](tools/tests/scroll_actions.lua) starts from private copies of Impasse Valley 1F. It supplies identified scrolls, sets up targets and uses controller input to read or toss each scroll. The [checks](tools/test_scroll_actions.py) compare the English names, commands and messages with the resulting game state. Both runs matched.

| Text ID | Scroll | Observed in v2.48 |
|---|---|---|
| 863 | Detonate | Shiren went from 40 HP to 10, 4 to 1 and 3 to 0 immediately after damage, before turn recovery. Two nearby Mamuls died for 4 EXP total. On survival a carried Big Rice Ball became a Grilled Rice Ball. |
| 864 | Bigroom | The scroll was spent with no change in Impasse Valley (route 10) or with route 12. Substituting Match Cave's route ID 21 on the same layout opened the walls. The route check at CPU `$C3:2147` reads WRAM `$7E:D5EE` via `$C6:27DB`. |
| 865 | Monster House | The game announced a Monster House. Traps rose from 3 to 13, floor items from 6 to 15 and monsters from 9 to 13. |
| 866 | Confuse | Two Mamuls in the room gained confusion. Their timers read 21 at activation and 20 after the reading turn. A monster outside the room stayed at zero. |
| 867 | Genocide | **Toss** hit a Mamul and removed both Mamuls for zero EXP. The ban in WRAM `$7E:8996` still held species 1 on 2F, with no Mamuls present. CPU `$C2:8AAF` records the species and `$C2:0B8F` checks it during generation. **Read** spent the scroll on a hint and left both monsters and the ban unchanged. |
| 869 | Lost | After Light revealed the floor, Lost hid the distant rooms again. A remote map region went from 0 to 996 blue pixels and back to 0. The trap, item and monster counts stayed the same. |
| 870, 871 | Heaven and Earth | Each lifted the curse on its equipped +2 item and raised it to +3. Each also raised an uncursed +5 item to +6. With the Katana or Bronze Shield unequipped, the scroll was spent with no upgrade. |
| 873 | Withdraw | A Holding Pot dropped its item at Shiren's feet and regained one free slot. A Blessing Pot kept its item. Both attempts consumed the scroll. |
| 874 | Slippery | Shiren walked onto a Big Rice Ball and left it on the ground. The pickup restriction in WRAM `$7E:89B6` cleared on 2F. |

**English build.** Seven Info descriptions changed. Monster House, Lost and Slippery already matched the observed behavior. All ten descriptions and their **Scribe** hints fit. Compared with the previous build, only scroll text, its pointers and the ROM checksum changed.

### Time Bomb through Introduction Letter

Run `python3.11 tools/test_scroll_final.py` for 17 Mesen scenarios and 36 reviewed regions under `build/scroll-final-*/screens/`. The [fixture](tools/tests/scroll_final.lua) supplies items on private copies of Impasse Valley 1F. It uses controller input for pickup, placement, reading and stair travel. The [checks](tools/test_scroll_final.py) compare names, messages and rendered text with the resulting inventory, floor, enemies and shop selection. The shop tests substitute route 4 and floor 9 before climbing to 10F.

| Text ID | Scroll | Observed in v2.48 |
|---|---|---|
| 875 | Time Bomb | Pick it up, then use **Put**. Placement counts as turn one of five. Shiren stayed over it, lost 7 of 15 HP on turn five and his Big Rice Ball became grilled. Reading the scroll spent it on a hint. |
| 876 | Haven | After pickup and **Put**, the adjacent Mamul moved off its square and Shiren took no damage. Placing a Monster Map Scroll instead let the Mamul hit for 2 HP. Reading Haven spent it on a hint. |
| 877 | Gather | Created three monsters next to Shiren. The total on the floor rose from 9 to 12. All three attacked that turn, costing 4 HP. |
| 878 | Wakeup | Cleared light sleep on five monsters in other rooms. A separate monster's sleep timer stayed at 140 immediately after the effect. |
| 879 | Rice Ball | Shiren chose a Katana and the same inventory record became a Big Rice Ball. |
| 880 | Return | Shiren reached Valley Inn with his Big Rice Ball. High Scores showed “Escaped with a Return Scroll.” against the 1F entry. |
| 882, 883 | Monster Map and Item Map | The first revealed red monster marks and set WRAM `$7E:BE60`. The second revealed item marks and set `$7E:BE61`. Each left the other flag clear. Both flags were clear on 2F. |
| 884 | Aura Fade | Removed nine supplied auras and set `$B1:7F3B` until the floor changed. The v2.48 aura routine at CPU `$4E:5240` skips its chance roll while this flag is set. |
| 885 | Introduction Letter | A loose letter, including a cursed one, let the game select shop room 4 on the test floor. Both the letter in a Holding Pot and a Blank Scroll carrying the six bytes for **LETTER** left the floor without a shop. Reading the letter consumed it and displayed the recommendation. |

**Pickup matters.** The v2.48 pickup routine at CPU `$4F:7560` sets the flag at WRAM `$7E:8D8C` plus the item record index. Placing Time Bomb or Haven directly in the starting bag bypassed that routine in early tests. The replays now walk onto each scroll and verify the flag before **Put**. The scroll uses a separate fuse from the [Time Bomb trap](#time-bomb-through-gamara-switch).

**Shop conditions.** For each letter test the fixture sets the same random seed byte. CPU `$47:D800` checks the loose items in the bag. With no loose letter, the normal test at `$4F:E080` took the low five bits of 211 and rejected 19 against a threshold of 16. A loose letter bypassed that roll. The remaining checks still require an eligible floor and a suitable room. The tests confirm the separate stock flag at `$B5:7E2F` during generation. The replacement table at CPU `$47:80E0` contains sixteen copies of item `$CB` (Surprise Pot). This table is code evidence only. These runs did not exercise a stock replacement.

**English build.** Eight Info descriptions changed. The two map descriptions already matched the observed results. All ten windows fit with their **Scribe** hints. Only scroll descriptions, their pointers and the checksum changed from the preceding development build. All 12 [gameplay batches](GAMEPLAY.md) now have evidence.

### Blank Scrolls

Choose **Scribe** on a Blank Scroll and enter the spell shown in the desired item's **Info** window. For example, enter **Light** to reveal the map or **Slash** for Airslash. Capitalization is optional. You can write only once. [The spell list](text/spells.tsv) uses item name IDs and contains 35 effects plus five alternate spellings for Monster House. The first spelling in each row supplies the in-game hint.

FD2FSMB moved the active spell table. CPU routine `$C3:091F` searches IDs 2624–2660 and returns `$56 + (ID - 2624)`. The Blank Scroll and reserved slots keep their line breaks. IDs 2662–2666 all resolve to Monster House. The two ground checks for Haven now use ID 2650 in place of the old ID 1228. The two for Time Bomb already use 2649. The old retail spell table can stay in Japanese. Compare the author's `白紙の巻物.txt` in the decoded notes.

At CPU address `$C4:C0E0` the comparator folds the English font's lowercase letters to uppercase and checks the full spelling through its terminator. The six-letter editor, item storage, save format and effect dispatch stay as in v2.48. The older English disassembly uses eight letters. Avoid porting those extra bytes into this hack. Use a separate save for development. Previously written Japanese spellings are unsupported.

The Mesen spell suite sends 229 inputs through the original lookup routine and all four ground checks in a disposable ROM copy. A gameplay test supplies an unwritten Blank Scroll when the game creates the starting Big Rice Ball. On resume the game regenerates the floor and replays saved actions, so the test supplies the same starting item each time. Controller input writes **LIGHT**, suspends the run, reopens it in a new process and reads the scroll. The test checks the saved spelling, effect `$58`, reveal message and map. Separate runs check the messages for an unwritten scroll and the invalid six-letter spell **ABCDEF**. The [gameplay tracker](GAMEPLAY.md) covers all 35 ordinary scrolls. The spell matrix checks lookup separately. Only **LIGHT** has a full controller test from writing through restart and reading.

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

To repeat the English regression, keep the pilot for the older journal check. The following commands rebuild both versions and require the reviewed development hash.

```sh
python3.11 tools/reinsert_text.py
python3.11 -m unittest discover -s tools/tests
python3.11 tools/build_english.py
python3.11 tools/build_english.py --dev
python3.11 tools/regression.py --jobs 4 --sha1 84b8a41d36a06416af6d808532c66ef800145b2b
```

[The full runner](tools/regression.py) runs every top-level `tools/test*.py` script, including `test.py` with `--cores --menus`. It checks the development hash before and after each suite, checks the inventory of reference files and compares each suite's reported region counts with its references. The individual suites check the pixels. Each log in `build/full-*/` points to that suite's output. Review the boot screenshots for each emulator. A single suite runs at a time by default. Reduce `--jobs` on slower machines because some suites already run up to four processes. For a new build, supply its hash or omit `--sha1` to use the hash at launch.

For individual Japanese baseline and pilot checks, use the following commands.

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
9. **Translate the remaining text.** Complete. [Names and rankings](#names-and-rankings), [inventory and menu text](#inventory-and-other-menus) and [Blank Scroll input](#blank-scrolls) are in the development build. The [equipment seal tests](#equipment-seals) cover the Info and Unseal windows. The [bestiary and ranking details](#bestiary-and-ranking-details) now have a dedicated replay. The [dungeon replay](#combat-and-dungeon-messages) covers attacks, defeat, a trap and sleep. The [journal replay](#run-history-and-dungeon-selection) covers Run history, stats and dungeon selection. The [Valley Inn replay](#valley-inn-dialogue-and-signs) covers the swap tutorial, town signs and selected conversations. The [Bamboo Village replay](#bamboo-village-and-companions) reaches Pekeji in the shop. The [Summit Town replay](#summit-town) reaches Gaibara and Toshio. The [later town replays](#boulder-valley-and-cave-river-town) cover Surala, a courier and both town entrances. The [story replay](#land-of-the-sun-and-story-captions) checks the Land of the Sun, the Golden City, the opening narration and ending captions. The [prompt tests](#puzzle-and-editor-prompts) cover Fei, the trap editor and signed input. The [opening graphics](#opening-graphics-and-title-screen) use native loaders. Keep the copyright tilemap attributes compressed to preserve boot timing. The [staff credits](#staff-credits) end five bytes before the copyright tiles. The [dungeon title cards](#dungeon-title-cards-and-floor-numbers) cover records 25–28. Keep the three-digit checks for Fei's puzzle 100. The [61 illustrated area cards](#additional-area-cards) include 60 English titles and the intentional scrambled symbols. Keep records 64 and up on their own pointer table. The [font and command audit](#font-and-command-audit) covers the clear badges and menu bitmaps. The [item and trade replay](#item-names-shops-and-warehouses) checks naming, payments, warehouse trades and storefront icons. The [pot replay](#pots-and-courier-deliveries) checks the courier warning, deliveries to Valley Inn across adventures and the High Scores screen. The [identification and fusion replay](#identification-and-fusion) checks the ID Pot, Identify Scroll and equipment seals after a restart. The [staff and mixed fusion tests](#staff-charges-and-mixed-recipes) cover charge limits, item replacements and seal order. The [conditional recipes](#blessings-curses-and-full-seal-slots) cover blessings, curses, recipe priority and full bracers. The [monster ability replay](#theft-and-item-changes) checks theft, the Todo Shield, rice balls and Weeds. The [curses and rust tests](#curses-and-rust) check Norojo, Midoro and Odoro, including bracers, Purify and Chrome. The [trap replay](#trap-modification) checks all eleven choices on the test floor, Break trap, cancellation, pickup and interruption. The [Speech Seed replay](#speech-seed-jokes) checks all 24 jokes and three monster reactions. The [disarming tests](#disarming-and-the-grip-bracer) check all four Armor levels, shield recovery and Grip protection. The [Daikon tests](#daikon-throws-and-protection) cover poison, confusion, sleep, frenzy, protection and item pickup. The [Gaze tests](#gaze-hypnosis) cover forced actions, item use and the priority of Clear Mind over Echo. The [Skeleton Mage replay](#skeleton-mage-spells) covers all 21 staff slots with Bronze and Echo Shields. The [Hermit replay](#hermit-spells) checks Sapped, repeat casts, Echo, healing and cures. The [Dragon replay](#dragon-fire) checks fire, Scales, Return, equipment resonance and Flame Priest attacks. The [Tank replay](#tank-shells) checks shell damage, Blast, Return and the Katana pairing. The [Bandit replay](#bandit-arrows) checks all twelve arrow choices, pickups, poison and missed explosions. The [archer replay](#bowya-and-kid-tank) checks hits, misses, piercing and recovery. Keep arrow hit ID 190 on one line so damage fits below it. The [Debuta replay](#debuta-rock-throws) checks rock throws, stacked Counter seals and the Gitan Shield. The [weapon replay](#gitan-club-and-toss) checks Gitan payments and Toss against all six matching families plus Bandits. The author's notes include Bandits, but they receive no bonus in v2.48. The [combined seal tests](#combining-weapon-seals) cover all nine families with multiple weaknesses. A stopped Urchin uses the `$D8` name and keeps the `$CC` damage bonuses. The [Sleep and Daze tests](#sleep-and-daze-on-swords) cover both weapon seals, repeated hits and Dotanuki resonance. The game checks 32 possible rolls, despite the 31 in the notes. The [shield tests](#sleep-and-daze-on-shields) show that point-blank arrows can trigger both effects. The [Blind and Mirage sword tests](#blind-and-mirage-on-swords) cover both herbs, stacking, expiry and the frightened Mamul's retreat. The [Blind and Mirage shield tests](#blind-and-mirage-on-shields) cover the one-tile cutoff, stacking and Debugon's retreat. The [Seal and Slow sword tests](#seal-and-slow-on-swords) cover Bowya, turn order and Dotanuki resonance. Four copies of Seal give 16 in 32 in v2.48. The [shield tests](#seal-and-slow-on-shields) confirm that the Seal and Slow chances swap on shields. Use the v2.48 ROM tables for the wiki. The [Hex tests](#hex-on-swords-and-shields) finish the planned status group. Hex makes a separate one-bit check for each missing effect. Seal clears confusion. The [clear-record tests](#clear-records-at-valley-inn) cover all ten boards, low scores and faster times outside the top 20. The [results replay](#victories-and-defeats) checks victories in all ten ranked dungeons and five defeats through a restart. [Kron’s Blessing](#krons-blessing-at-valley-inn) covers all five choices, cancellation, dungeon resume and ranking labels. Fei’s victory unlocks the sign. Keep the timer on ranking ID `$7E:D62C` because Final Problem and Impasse Valley share route 10. The Scroll Cave tests check Gaibara on 15F and 16F, both rewards and the 99F badge. The Food God Shrine tests check Naoki's 16F threshold, declining the offer, all three meat rewards and the 99F badge. The Impasse Valley replay covers the Mashoku Bug fight, Condor rescue, ending, journal badge and records sign. Leave the invisible event actor in slot 10 awake on Waterfall Cave 30F. The blessing tests cover equipment, trap EXP, companions, changing form and Super mode. The [Valley Inn guest](#valley-inn-guest-and-unranked-dungeons) has 33 choices after the Condor rescue. Practice starts on Trial Dojo 1F. All 33 [unranked victories](#unranked-victories-and-completion-marks) returned Shiren to Valley Inn and kept their marks through a restart. [Fei's puzzles](#solving-feis-puzzles) 1 and 100 passed through a restart, including Big Room (2795). [Trap batch 1](#pitfall-through-summon-trap) covers ten effects and all three pitfall rules. [Trap batch 2](#rice-ball-through-large-mine) covers nine more effects, including the Large Mine survival threshold and the Spoil Trap name change. [Trap batch 3](#time-bomb-through-gamara-switch) completes all 30 traps. Keep the 25-turn Blind timer for Shiren and the post-loss Gamara Switch check in the wiki notes. [Batch 4](#gyazar-through-kimen-musha) covers Gyazar through Kimen-Musha, including all four Honey and rabbit ranks. [Batch 5](#ghost-musha-through-impasse-dragon) covers possession, the Miracle Chicken threshold, Peetan drops and six other families. [Batch 6](#spinning-polygon-through-teasing-monkey) covers Spinning Polygon through Teasing Monkey, including the one-line Puffer HP loss message. [Batch 7](#staring-snake-through-keyaki) completes the 64 monster entries. Tanmomo gains current HP on each attack attempt, even on a miss. [Batch 8](#hiding-pot-through-todo-pot) covers Hiding through Todo. [Batch 9](#gaibara-pot-through-surprise-pot) completes all 24 pots. [Batch 10](#bigpot-through-massacre) covers Bigpot through Massacre. [Batch 11](#detonate-through-slippery) covers Detonate through Slippery. [Batch 12](#time-bomb-through-introduction-letter) covers Time Bomb through Introduction Letter and completes all 153 [gameplay entries](GAMEPLAY.md). The [final English review](#final-english-review) is complete. The [full regression](#full-development-regression) passed on the reviewed build. Expand the Mesen tests as each screen changes.
10. **Prepare the English v2.48 player wiki before the full FXPak Pro run.** [Published on GitHub Pages](#step-10-progress). Use the [Japanese guide](https://w.atwiki.jp/hack_shiren/pages/1.html) as the topic list and credit the contributors. Its menu says v2.47, the [dungeon list](https://w.atwiki.jp/hack_shiren/pages/56.html) says v2.35 and the [FAQ](https://w.atwiki.jp/hack_shiren/pages/42.html) links v2.48. Check each topic against the author's v2.48 changelog, the verified NP hack tables and the project's Mesen tests. Use the English patch's terms and explain corrections in original prose. In both dungeon guides, warn players to [leave one bag slot free](#leave-one-bag-slot-free-for-dungeon-rewards) before talking to Naoki or Gaibara. Cover dungeons, items, prices, monster behavior, traps, seals, resonance, fusion and Blank Scrolls. Check the finished guide on desktop and mobile and prepare it for GitHub Pages on this repository. Keep ROMs, saves and source archives out of the site.
11. **Gate: full playthrough on the console** before any release, plus a boot-and-save check on each target emulator.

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
