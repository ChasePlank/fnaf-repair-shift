# Five Nights: Repair Shift — Design Doc

A non-commercial FNAF fan visual novel made in Ren'Py. The player is a night guard who repairs broken animatronics, one per night. Each FNAF game is its own chapter. Five Nights at Freddy's and its characters belong to Scott Cawthon. This project is for fun, not for sale.

The base game is not 18+.

## Core mechanic: repairs

Every repair night has **3 skill checks**:

| Check | What it is | Difficulty |
|---|---|---|
| 1. ARMS | Reattach and calibrate the arms | 1 hit, widest zone |
| 2. LEGS | Reattach and calibrate the legs | 1 hit, faster needle |
| 3. FULL REPAIR | Core, face, voice, final calibration | 3+ hits in a row, needle reverses direction every other hit, zone shrinks each hit |

- A needle sweeps around a ring. Press **Space / Enter**, **click**, or **tap** when it's in the white zone. The red sliver at the start of the zone is a **GREAT** hit.
- Pressing early, missing, or letting the needle pass is a **failure = death** (jumpscare, then "YOU DIED").
- **No rollback.** Retry by loading a manual save. The game reminds players to save at the start of each night.
- Story choices raise **trust** and can give a **zone bonus** on the final check (picking the "right" part for that animatronic).
- Later nights speed the needle up slightly (`nd` multiplier in each route).
- **Assist Mode** (Preferences → Repairs) slows the needle and widens zones.

## Chapters

### Chapter 1 — Freddy Fazbear's Pizza (FNAF 1) — BUILT
- Setting: the original location, abandoned. Phone Guy left tapes on the answering machine.
- Nights 1–4: player chooses the order, one per night: **Freddy, Bonnie, Chica, Foxy**.
- Night 5: **Golden Freddy**. He's the most broken, so his checks are harder (2 hits on arms and legs, 4 hits on full repair, faster needle, smaller zones).
- Ending: trust ≥ 10 → "The Last Show", otherwise "Closing Time". Both **unlock Chapter 2**.

### Chapter 2 — The New Location (FNAF 2) — BUILT
- Roster: **Toy Freddy, Toy Bonnie, Toy Chica, Mangle** and **Withered Freddy, Bonnie, Chica, Foxy**. No Balloon Boy, JJ, or Golden Freddy (he was the Chapter 1 finale).
- The player first picks a group (Toys or Withered), then repairs everyone in it, one per night, in any order. The other group only opens after the first group is finished.
- **Mangle is harder** (2 hits on arms and legs, 4 hits on full repair, faster needle).
- Finale: **the Puppet**. The player repairs her **music box**, not her. Hold to keep it wound while the meter drains faster and faster. If it runs out, the Puppet rises and you die. Order: wind, then CRANK, then wind, then COMB & SPRING, then wind, then FULL REPAIR (a harder check).
- Ending: trust ≥ 16 gives "The Gift", otherwise "The Quiet". Both **unlock Chapter 3**. The Puppet sends the player 30 years ahead.

### Carry-over and memory
- **Good endings make the next chapter easier**: a Chapter 1 good ending gives easier Chapter 2 checks, and a Chapter 2 good ending gives easier Chapter 3 checks, and so on (needle ×0.88 speed, wider zones).
- **Only the finale characters remember earlier chapters** (the Puppet and Springtrap). Everyone else meets the player fresh.

### Chapter 3 — Fazbear's Fright (FNAF 3) — BUILT
- Thirty years later. The Puppet sends the player here, but **she is gone when they arrive**.
- Phantoms: **Phantom Freddy** (missing his microphone), **Phantom Chica** (missing her cupcake) and **Phantom Foxy** (missing his hook). There's no Phantom Bonnie.
- Nights 1–3: the player picks one phantom per night and searches Fazbear's Fright for its item (arcade, prop storage, vents, old attraction rooms). **No skill checks.** Each wrong spot gives a clue and a harmless phantom jumpscare, because phantoms are hallucinations. Finding the item makes the phantom **ascend**, and it's gone for the rest of the game.
- Night 4: Springtrap confronts the player. He **remembers Chapters 1 and 2**. The player finds his weakness in three places (springlock manual, old Phone Guy tape, a pipe falling on his knee) and takes a crowbar. **A crowbar to the knees.**
- Night 5: the fight. Springtrap chases the player into the office. Then the checks alternate between **SWING** (hit his knees, and he cries out in pain) and **DODGE**, and every round gets faster with smaller zones.
  - It takes 3 knee hits to win and 3 misses to lose, but **the player is never told either number**.
  - **The fight is rigged.** The third knee hit is far harder than anything before it, and if somebody lands it anyway, Springtrap catches the crowbar.
  - Losing is **not a game over**. Springtrap sends the player into the Chapter 4 nightmare, and he is gone when they wake up there.
- Ending: calm ≥ 6 (phantoms found quickly, kind choices) gives "Set Free", otherwise "Still Haunted". Both **unlock Chapter 4**. A good ending makes Chapter 4 easier.

### Rule: chapter hand-offs
The character who sends the player to the next chapter talks to them about it first. When the player arrives, that character is gone.

### Chapter 4 — The Nightmare (FNAF 4) — BUILT
- **Real-time survival**, played like the original FNAF 4. It's not a visual novel: no dialogue and no choices. The nightmares never talk; they're in your head and just want you dead.
- **Intro tutorial** before Night 1 ("THIS CHAPTER IS DIFFERENT") explains that the nightmares are timed and that death can come at any moment, then walks through the controls.
- **5 nights, 5 real minutes each** (12 AM–6 AM).
- Views: room, left door, right door, closet, bed. Keys: A/D/W/S, F or Shift for the flashlight, Space to hold doors or the closet. On-screen buttons handle touch.
- Rules: if you hear breathing at a door, hold it shut and don't use the light. Far down the hall, the light scares them off. Foxy moves through closet stages. Freddles pile up on the bed.
- Roster: Nightmare Bonnie, Chica, Foxy, and Freddy, and **Nightmare Fredbear on Night 5**. Difficulty goes up each night.
- **Death → Retry Night** (restarts that night from 12 AM), Load a Save, or Main Menu. You can't save during a night; saves happen between nights. If the game menu interrupts a night, the night restarts.
- Assist Mode: captions for audio cues plus more reaction time. A good Chapter 3 ending also gives a little extra slack.
- Ending: wake up in the Sister Location elevator. ≤3 total deaths = **WIDE AWAKE** (good, Chapter 5 is easier), otherwise **STILL DREAMING**. Unlocks Chapter 5 (currently a stub).

### Chapter 5 — Sister Location (FNAF 5) — BUILT
- The player arrives (silent elevator) **after Ennard has escaped** and the animatronics have been **scooped**: empty shells. The facility is isolated.
- **HandUnit** greets you. He thinks you're the new technician getting things ready for "showtime", calls you "Eggs Benedict", and has no idea what happened, here or in earlier chapters.
- Each repair has **four** skill checks: arms, legs, **face**, then the full repair (hardest).
- Choices are **timed** and meant to feel rushed: 7 s on Baby's day, 5 s on Days 2–4, 4 s in the Ennard chase (Assist Mode +50%, good Ch4 ending +20%).
- A wrong answer, or running out of time, makes it worse: it fills that animatronic's meter (max 3 = death) and makes the next skill checks faster.
- **Circus Baby** can help, but you have to ask: once she's fixed, timed choices show "Ask Circus Baby for a hint". The clock keeps running. She knows what's needed in this chapter but nothing about earlier ones.
- Day 1: **Circus Baby** (easiest; she talks you through her own repair, with no meter).
- Day 2: **Funtime Freddy**, ANGER. He angers easily; use **Bon-Bon** to keep him calm.
- Day 3: **Funtime Foxy**, SEEN. He sees; be stealthy (move in the dark, freeze in the light).
- Day 4: **Ballora**, NOISE. She hears; be quiet (move under the music).
- Day 5: **Ennard returns.** He knows everything from Chapters 1–4. A chase with timed choices (CLOSE meter) and dodge checks: power the Scooping Room at the Breaker Room, lead him through Ballora Gallery, bait him onto the platform, dive, hit the SCOOP button.
- Death is a normal game over (load a save).
- Endings: 4 or fewer mistakes = **SHOWTIME** (good, Chapter 6 easier), otherwise **SCOOPED OUT**.
- Hand-off: Circus Baby tells you about a new pizzeria and sends you up the elevator. When you arrive, her voice is gone. Unlocks Chapter 6.

### Chapter 6 — Freddy Fazbear's Pizzeria (FNAF 6) — BUILT (except the final battle)
- No fixed number of days. The chapter ends once all three salvages are fixed or passed and every shop item is bought. Nights past 5 keep Night 5 difficulty.
- **Day:** a two-tab shop (INCOME and REPAIR). Buy any mix until broke, then press CONTINUE (bottom right) to start the night. Income items show the passive income now and after buying. Ladders: Stage (Small/Medium/Large, holds 1/2/4 animatronic slots), Ball Pit, Decorations (basic/colorful), Arcade (12 tiers, each adds a machine and income), Animatronic gang (Trash Gang, Nedd Bear, Frog, Lefty, Molten Freddy and Scrap Baby, Rockstar Freddy/Chica/Bonnie/Foxy; gated by stage level). Passive income is paid after each night. Work (once a day, two non-lethal checks) boosts early money. REPAIR tab: failed salvages (4 checks: arms, legs, face, full; failing is death, load a save), standard or premium parts (x1.5, zones +12), and Retry Salvage for coins.
- **Arcade** (max 100 coins a day): Flappy Parrot (arcade tier 1, 1 coin per point), Afton Run (tier 2, the dino game: Purple Guy runs, ghost kids are the cacti, the Puppet flies where the birds were, duck under the low ones, 1 coin per 100 points), Fishing (tier 3, dive for fish, dodge urchins, 1 coin per fish), Duck Dive (tier 4, pool of 18 fake ducks, pick 3, the number on the bottom is the coins). A new minigame is planned for each later upgrade. All art is placeholder shapes in `game/arcade.rpy`.
- **Night:** real time, 5 minutes, Retry Night on death. Desk, left vent, right vent, front hall. Motion detector (amber/red). Light, shock/shutter and audio lure. Sounds are panned left or right.
  - **Scraptrap** is always there. Hold the light on him at the front. He can never be fixed.
  - **Lefty:** hold shock at the front. **Scrap Baby:** audio lure when she's at the grate. **Molten Freddy:** hold the shutter, and never use the lure near him.
  - Night 1 is Scraptrap only. After that, every animatronic whose salvage failed shows up every night. Fixed or passed ones don't.
- **Salvage:** 6 AM after Nights 1, 2 and 3 (Molten Freddy, Scrap Baby, Lefty). Shock the glowing eyes in time. 3 strikes fails it. Not death. You can't abandon one.
- **End (finale, built):** When ready, pressing Continue starts the finale instead of a night. Scraptrap remembers the guard and threatens him. Molten Freddy, Scrap Baby, Lefty, the trash gang and the rockstar band stand behind the guard. Scraptrap panics and flees through the front door. A cutscene chase ends in the empty lot. Scrap Baby says maybe the Pizzaplex. Unlocks Chapter 7.
- **Chapter 7 (stub):** Freddy Fazbear's Mega Pizzaplex (Security Breach), the final chapter (built).
- **Planned for Chapter 7:** Helpers come only from Golden Freddy (Chapter 1), the Puppet (Chapter 2) and Circus Baby (Chapter 5). Nothing from Chapters 3 or 4. A good ending in that chapter makes its helper stronger. The data hook is `helper_strength()` in `chapter6.rpy`.

## Fan-made characters
The user plans to mix canon and fan-made animatronics. See the header of `game/characters.rpy` for how to add one.

## Content
Base game: horror, jump scares, dark themes. No 18+ content in the base game.

## Chapter 7: The Ruin (Security Breach: Ruin)
Top-down stealth (`game/ruin.rpy`, story in `game/chapter7.rpy`). All art is drawn from shapes.
- Glamrock Freddy, Chica, Monty and Roxy are hostile. Freddy, Chica and Monty see (cones), Roxy is blind and hears.
- Sixteen color-coded parts (orange Freddy, yellow Chica, green Monty, purple Roxy, four each) are placed at random across ten rooms. Monty's four always land in rooms reachable before the barricades open. Eight blue parts (Bonnie, 4 per repair) appear in hidden alcoves after the Bonnie body note is read.
- Forms: ruined is the most broken and is where everyone starts. The first repair (2 parts, 4 for Bonnie) brings them to shattered, which is less broken but still an enemy (slower, smaller range). The second repair restores them: no longer an enemy, and a buff unlocks that the game does not announce beforehand: Freddy chest (10 s invincibility), Chica voice (stun), Monty claws (open the Raceway and Bowl barricades), Roxy x-ray (parts show from anywhere).
- Repairs are skill checks at the Parts and Service terminal in each safe room. The terminal is offline until the "stage" memo is read. A short stock shows "Insufficient parts, X part(s) needed".
- Story order: Atrium, Rockstar Row, Monty's Gator Golf, Catwalks, Chica's Bakery, Glamrock Salon, then Roxy Raceway and Bonnie Bowl (need Monty's claws), then Fazer Blast, then the Sinkhole (all four restored). The Superstar Daycare is open from the start.
- About 50 lore notes (`game/c7_lore.rpy` and `chapter7.rpy`). Each room has required notes that gate the story and optional ones. The HUD and map show lore found.
- Moon: every repair makes him hunt the player (faster and sharper). The flashlight stuns him briefly. The real fix is the Daycare: turn on both generators, then use the wrench to reboot him into Eclipse. Eclipse shows part hints and forgives one mistake per repair.
- Lore is from the canon games. The Bonnie note is prefixed "(this is only a theory)".
- Bonnie is an optional secret. Nothing requires him.
- Finale: choosing the Sinkhole shows a no-return warning. The restored Glamrocks (and Eclipse, suggested but not required) meet the player, Freddy carries the player down in his chest (not the invincibility ability), and the team splits up in the run-down pizzeria (the Pit room). In the Pit, Freddy's chest and Chica's voice have a 30 second cooldown. Monty's claws (V) are unlimited but need a barrier nearby, and Roxy's x-ray (X) is unlimited but needs a hidden part in the room (a fuse). The fuse powers the door to Burntrap's recharge room. He slams the glass, the door shuts behind the player, and the allies run to the sound. Then Burntrap says he controls the power and thanks the player for restoring the Glamrocks. With Eclipse, Eclipse drops from the ceiling, Burntrap tries to override him, and Eclipse fights it and sends the player to the computer. Without Eclipse, the others reach the door, Burntrap starts the hack and focuses Monty, Roxy sees it with x-ray and calls it out, and Freddy holds Monty back (Burntrap cannot see who is winning). The player reaches the console and clears five skill checks. With Eclipse, a fail shuts him down and the same body wakes as Moon, who hunts the player in the sealed hall (hide or use the flashlight) until Eclipse takes over again, then the check is retried. Each fail makes the hunt longer (10 s plus 8 s per fail). Without him, fail 1 lets Monty beat Freddy, fail 2 takes out Roxy, fail 3 takes out Chica, and fail 4 opens the door and they kill the player. They are corrupted, never destroyed. Winning cuts the hack and everyone returns to normal. The allies run in and check on the player, then all confront Burntrap. He says "I always come back." The player answers "We'll see about that" and does one easy skill check at the console (connect two dots, no barriers). The station catches fire with Burntrap inside, and Chapter 7 is the last chapter: it ends on "The End" and then the rolling credits.
- Tests: `tools/check_ruin_data.py` checks room data and reachability; `devtest_ch7_bot` plays the whole chapter.

## Credits
`game/credits.rpy` holds the `CREDITS` list. Add artists, musicians and voice actors there and they roll after the ending. A Credits button is in the navigation menu.

## Endings (Chapter 7)
- Good: the good section of Chapters 1 to 5 earned, all four Glamrocks restored, and Eclipse saved (Moon rebooted in the Daycare).
- Neutral: Eclipse not saved, or anything else not fully done.
- Bad: death in the finale. Death restarts every console skill check, with no checkpoints. The bad ending is recorded (`ch7_bad`) and the player can retry.
- Secret: restoring Bonnie. Not built yet (`c7_secret_ending` is a hook).


### Secret ending (in progress)
Secret = good criteria plus Bonnie restored before the Sinkhole; Eclipse must be fixed to reach Bonnie. During the Eclipse targeting, Bonnie drops in, jump-kicks the door across the room, pulls Burntrap out of the station (cutting the hack), and slams him head first into the concrete. Remaining scenes pending from the author.

Secret ending update: the Moon hunt in this scene is scripted (not a real hide hunt). After the slam a gore warning offers Watch or Skip. Watch: Bonnie dismembers Burntrap (alive throughout), burns the pieces in the open station, then throws the head in. Skip jumps to Bonnie's sigh. Then the crew hugs Bonnie, he thanks the player, the player replies, and a blinding light comes from the doorway. Remaining scenes pending.

Bad endings (no retry, load a previous save): a failed repair, and being caught by Moon in a hunt ("you didn't hide"). Room deaths and the console hack failure keep a retry button, and all have their own message.

Secret ending update 2: Bonnie lights the fire from the console. After the light, Golden Freddy, the Puppet, Circus Baby and Lefty arrive, thank the player and recap their chapters. Their eyes glow, everyone teleports to the entrance, the Pizzaplex and everyone in it is restored, and the Ch7 animatronics thank the helpers. Remaining scenes pending.

Secret ending update 3: helpers grant free travel between locations from the entrance as a prize. The secret end card has a Continue button that opens an explore hub (placeholder descriptions per location, secrets pending), then credits.

Explore: hidden Chapters-menu entry, appears once the secret ending's Continue has been reached (persistent.endings has ch7_explore). Opens the entrance hub with canon lore pages for each location.

Explore collectibles: 35 finds (3 lore drops and 2 prizes per chapter location), found by searching spots in the hub. Inventory screen with chapter tabs, unfound items shown as '?', each find has a description. Lore cross-checked against the FNAF wiki. Persistent: persistent.explore_found.
