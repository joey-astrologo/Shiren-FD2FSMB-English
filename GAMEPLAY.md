# Step 9 gameplay tracker

[Return to the Step 9 checklist](DEVELOPMENT.md#step-9-progress)

All 12 gameplay batches are complete. The 153 entries below cover the selected interactions for traps, monster encounters, pots and scrolls. Fei's puzzles, the English review and the [full regression](DEVELOPMENT.md#full-development-regression) complete the other three batches. Step 9 finished with 15 of 15 batches complete.

| Group | Entries | With evidence | To review | Batches left |
|---|---:|---:|---:|---:|
| Traps | 30 | 30 | 0 | 0 |
| Monsters | 64 | 64 | 0 | 0 |
| Pots | 24 | 24 | 0 | 0 |
| Scrolls | 35 | 35 | 0 | 0 |
| **Total** | **153** | **153** | **0** | **0** |

## How to count progress

One entry covers one documented interaction, such as a trap firing, a monster stealing an item or a pot changing its contents. A menu label, a spell lookup or a screenshot of an item description alone earns no credit. For monsters, a check can cover one rank or one weakness. Each finding should say exactly which interaction was tested.

Use existing evidence first. For new findings, link to a Mesen result or a specific v2.48 code path and distinguish the two. Check any changed English in Mesen. Record the IDs covered and update the counts even when a batch is only partly complete. Mark a batch complete when each listed ID has evidence. Keep any unresolved question visible.

## Planned batches

The groupings follow source order for tracking. Related effects can be tested together. A batch can span several sessions, and one session can cover several batches. New variants stay in the notes for their entry. Track bugs separately on the [main checklist](DEVELOPMENT.md#before-the-english-wiki).

| Batch | Group | IDs in this batch | First and last entries | Reviewed |
|---|---|---|---|---:|
| 1 | Traps | 2784, 2785, 2786, 2788, 2789, 2790, 2791, 2792, 2793, 2794 | Pitfall through Summon Trap | 10/10 |
| 2 | Traps | 2795, 2796, 2797, 2798, 2799, 2800, 2801, 2802, 2803, 2804 | Big Room through Large Mine | 10/10 |
| 3 | Traps | 2805, 2808, 2809, 2810, 2811, 2812, 2813, 2814 | Time Bomb through Gamara Switch | 8/8 |
| 4 | Monsters | 03, 0B, 0C, 0D, 0F, 10, 15, 16, 17 | Gyazar through Kimen-Musha | 9/9 |
| 5 | Monsters | 18, 19, 1A, 1B, 1C, 1D, 1E, 1F, 20 | Ghost Musha through Impasse Dragon | 9/9 |
| 6 | Monsters | 27, 29, 2A, 2B, 2C, CA, CB, CD, CE | Spinning Polygon through Teasing Monkey | 9/9 |
| 7 | Monsters | CF, D0, D2, D3, D4, D5, D6, D7, D9 | Staring Snake through Keyaki | 9/9 |
| 8 | Pots | 945, 946, 947, 949, 951, 952, 953, 954, 955, 957 | Hiding through Todo | 10/10 |
| 9 | Pots | 958, 959, 960, 961, 963, 964, 965, 966, 967 | Gaibara through Surprise | 9/9 |
| 10 | Scrolls | 853, 854, 855, 856, 857, 858, 859, 860, 861, 862 | Bigpot through Massacre | 10/10 |
| 11 | Scrolls | 863, 864, 865, 866, 867, 869, 870, 871, 873, 874 | Detonate through Slippery | 10/10 |
| 12 | Scrolls | 875, 876, 877, 878, 879, 880, 882, 883, 884, 885 | Time Bomb through Introduction Letter | 10/10 |

## Findings during Step 9

- **Batch 1, traps 2784–2786 and 2788–2794.** The [trap effect tests](DEVELOPMENT.md#pitfall-through-summon-trap) cover all ten entries in 15 Mesen scenarios. The three Floor tab predictions matched the pitfall destinations. Fei's Extra 2F led to a Monster House on 1F. Use this result and the v2.21p changelog for the wiki. The older dungeon notes disagree.
- **Batch 2, trap 2795 (Big Room).** In [Fei's puzzle 100](DEVELOPMENT.md#solving-feis-puzzles), stepping onto the hidden trap opened the room, extended visibility and exposed the staircase inside the south wall. Mesen confirmed both messages, the terrain change and Shiren's exit.
- **Batch 2, traps 2796–2804.** The [Rice Ball through Large Mine tests](DEVELOPMENT.md#rice-ball-through-large-mine) cover nine effects in 14 Mesen scenarios. Use the level-dependent Falling Rock minimum and the 3 HP Large Mine danger threshold for the wiki. The English name for 2802 is now Spoil Trap. Grilled Rice Balls survived the water.
- **Batch 3, traps 2805 and 2808–2814.** The [last eight trap tests](DEVELOPMENT.md#time-bomb-through-gamara-switch) complete the trap list. For the wiki, Blind lasts 25 turns for Shiren. Gamara checks for a letter only when the starting balance is at least 65,536 Gitan and the low 16 bits of the balance after the loss are at least 12,500. The replay verified two letter pickups. Vanish exposed a clipped Fullness value, now fixed in the development build.
- **Batch 4, monsters 03, 0B–0D, 0F, 10 and 15–17.** The [19 Mesen encounters](DEVELOPMENT.md#gyazar-through-kimen-musha) cover Gyazar's Sealing Staff resistance, Parthenos with and without Anchor, Kigni promotion, all four Honey dances, Nduba's ambush, Iron-Head's reach, a Tauros critical hit, all four rabbit spells and two Musha revivals. The revival counts under 17.
- **Batch 5, monsters 18–20.** The [23 Mesen encounters](DEVELOPMENT.md#ghost-musha-through-impasse-dragon) cover possession, Miracle Chicken's one-third HP threshold, Chicken's EXP, Dark Owl's room flag, Gator attack counts, Peetan warps and drops, Face-First Warrior's facing, summons and Impasse Dragon's jump. Treat the three pickups as examples for the wiki.
- **Batch 6, monsters 27, 29–2C, CA, CB, CD and CE.** The [31 Mesen encounters](DEVELOPMENT.md#spinning-polygon-through-teasing-monkey) cover all four ranks of Polygon, Ant, Dremlas, Puffer and Tanuki, two traps laid by Karakuroid, and movement by Haboon, Sneak Striker and Teasing Monkey. The Puffer's HP loss now fits with the glow message. The Todo Shield protected a staff against Ponpoko.
- **Batch 7, monsters CF, D0, D2–D7 and D9.** The [27 Mesen encounters](DEVELOPMENT.md#staring-snake-through-keyaki) cover Snake beams, Boar charges, Rat alarms, Crow Tengu and Chintala movement, Pochi's Seal, Chicken's glare, Tanmomo's growth and all four friendly characters' dialogue. The wiki should describe Tanmomo's gain as current HP. All 64 bestiary entries now have evidence.
- **Batch 8, pots 945–947, 949, 951–955 and 957.** The [19 Mesen scenarios](DEVELOPMENT.md#hiding-pot-through-todo-pot) cover all ten pots. A Dividing Pot needs room for both items. A Hand Trap Pot releases Shiren on turn 100 or on a floor change. Filling its last slot or wearing a cursed weapon prevented the trap.
- **Batch 9, pots 958–961 and 963–967.** The [20 Mesen scenarios](DEVELOPMENT.md#gaibara-pot-through-surprise-pot) complete all 24 pots. Throwing an Unbreakable Pot against a wall loses its contents. A Healing Pot takes the item even at full HP. Water Pot brackets show free space. Surprise Pots reject inserts and can release monsters along with items.
- **Batch 10, scrolls 853–862.** The [16 Mesen scenarios](DEVELOPMENT.md#bigpot-through-massacre) cover all ten scrolls. Bigpot stopped at ten slots. Rewind restored the start of 2F and consumed the scroll. Fastfoe doubled speed across rooms, while Slumber affected the current room and the Mamul attacked twice after waking. See the replay table for Airslash damage and the three Crisis outcomes.
- **Batch 11, scrolls 863–867, 869–871, 873 and 874.** The [20 Mesen scenarios](DEVELOPMENT.md#detonate-through-slippery) cover all ten scrolls. Detonate killed Shiren at 3 HP. Bigroom failed in Impasse Valley. Genocide required a toss and its ban carried into 2F. Withdraw emptied a Holding Pot but failed on a Blessing Pot.
- **Batch 12, scrolls 875–880 and 882–885.** The [16 Mesen scenarios](DEVELOPMENT.md#time-bomb-through-introduction-letter) cover the last ten scrolls. Time Bomb counted placement as turn one. Wakeup cleared natural light sleep and left timed sleep intact. A loose Introduction Letter passed the shop check even when cursed. A letter in a Holding Pot and a Blank Scroll marked **LETTER** both failed to grant the bonus.

## Evidence at the start of tracking

[Trap names](text/dungeon.json) use decimal text IDs 2784–2814 with blank 2787 omitted. [Pots](text/items.tsv) use decimal item name IDs 944–967. [Scrolls](text/spells.tsv) count each of the 35 effects once, including the Introduction Letter. Alternate spellings share an effect.

| Group | IDs | What the replay checked |
|---|---|---|
| Traps | 2806, 2807 | [Unequip with no gear](DEVELOPMENT.md#combat-and-dungeon-messages) and [Log movement and damage](DEVELOPMENT.md#trap-modification) |
| Pots | 944, 950 | [Holding and Storage](DEVELOPMENT.md#pots-and-courier-deliveries) |
| Pots | 948, 956 | [Identification and fusion](DEVELOPMENT.md#identification-and-fusion) |
| Pots | 962 | [Trap creation](DEVELOPMENT.md#combat-and-dungeon-messages) |
| Scrolls | 850, 872 | [Purify and Chrome](DEVELOPMENT.md#curses-and-rust) |
| Scrolls | 851, 852, 881 | [Identify](DEVELOPMENT.md#identification-and-fusion), [Light](DEVELOPMENT.md#blank-scrolls) and [Unseal](DEVELOPMENT.md#equipment-seals) |

[Bestiary IDs](text/bestiary.tsv) are hexadecimal. The 64 rows exclude item headings 2F–37 and spare rows 3A–3B. Separate forms can share a name. The two Urchin rows illustrate why we count rows instead of distinct names.

| IDs | What the replay checked |
|---|---|
| 01, 39 | [Mamul status counters](DEVELOPMENT.md#sleep-and-daze-on-swords) and [Kid Tengu combat](DEVELOPMENT.md#combat-and-dungeon-messages) |
| 02, 0E, 12, 21, CC, D8 | [Weapon weaknesses and Urchin forms](DEVELOPMENT.md#combining-weapon-seals) |
| 04, 2E, 38, D1 | [Bowya and Kid Tank arrows](DEVELOPMENT.md#bowya-and-kid-tank), [Bandit arrows](DEVELOPMENT.md#bandit-arrows) and [Toss against Moraby](DEVELOPMENT.md#gitan-club-and-toss) |
| 05, 0A, 23, 2D | [Theft and item changes](DEVELOPMENT.md#theft-and-item-changes) |
| 06, 11, 22 | [Debuta rocks](DEVELOPMENT.md#debuta-rock-throws), [Daikon throws](DEVELOPMENT.md#daikon-throws-and-protection) and [Tank shells](DEVELOPMENT.md#tank-shells) |
| 07, 25, 26 | [Hermit spells](DEVELOPMENT.md#hermit-spells), [Skeleton Mage spells](DEVELOPMENT.md#skeleton-mage-spells) and [Gaze hypnosis](DEVELOPMENT.md#gaze-hypnosis) |
| 08, 14 | [Flame Priest melee and Dragon fire](DEVELOPMENT.md#dragon-fire) |
| 09, 24, 13 | [Rust and curses](DEVELOPMENT.md#curses-and-rust) and [disarming](DEVELOPMENT.md#disarming-and-the-grip-bracer) |
| 28 | [Mashoku Bug defeat and the Condor rescue](DEVELOPMENT.md#impasse-valley-and-the-golden-condor) |
