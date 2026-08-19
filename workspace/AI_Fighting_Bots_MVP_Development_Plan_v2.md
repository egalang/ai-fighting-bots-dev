# AI Fighting Bots — Complete Revised MVP Development Plan v2

## 1. Project Overview

Build a web platform where registered players create, configure, and program AI-controlled fighting bots. Players can publish fighters and pit them against other players' fighters.

The core gameplay loop is:

```text
Create Fighter
    ↓
Allocate 100 Attribute Points
    ↓
Build Attack / Defense Program
    ↓
Publish Fighter
    ↓
Challenge Another Fighter
    ↓
Deterministic AI Battle Simulation
    ↓
Watch / Replay Battle
    ↓
Analyze Post-Fight Report
    ↓
Modify Fighter / AI
    ↓
Fight Again
```

The MVP should focus on the strategic fighter-building and AI-programming loop rather than graphics-heavy real-time combat.

---

# 2. Core Design Principles

1. **Players design the fighter; the AI fights automatically.**
2. **100 attribute points create meaningful tradeoffs.**
3. **Moves have stamina costs.**
4. **Stamina is a runtime resource.**
5. **Recovery restores stamina over time.**
6. **Speed affects action timing.**
7. **Power establishes the fighter's damage potential.**
8. **Toughness reduces incoming damage.**
9. **Accuracy and Agility affect hit/dodge outcomes.**
10. **Combat is resolved on a shared timeline rather than simple alternating turns.**
11. **Combat must be deterministic when given the same fighters and seed.**
12. **Every battle produces an authoritative event log.**
13. **The event log powers animation, replay, statistics, graphs, and the post-fight report.**
14. **Players must be able to understand why a battle was won or lost.**

---

# 3. MVP Fighter Attributes

Each fighter receives exactly **100 attribute points**.

Initial MVP attributes:

| Attribute | Purpose |
|---|---|
| Power | Influences baseline attack damage |
| Speed | Influences action execution time |
| Stamina | Determines available runtime action energy |
| Toughness | Reduces incoming damage |
| Accuracy | Influences attack hit probability |
| Agility | Influences dodge/evasion probability |

Example:

```text
Power       25
Speed       25
Stamina     25
Toughness   15
Accuracy     5
Agility      5
----------------
Total      100
```

The exact attribute formulas should be configuration-driven so balance can be adjusted without rewriting the combat engine.

---

# 4. Power and Damage

Every offensive action has a baseline damage value.

Example:

```text
Jab         Base Damage = 4
Cross       Base Damage = 7
Hook        Base Damage = 8
Uppercut    Base Damage = 9
Low Kick    Base Damage = 6
High Kick   Base Damage = 10
```

Power modifies this baseline.

Conceptually:

```text
Final Attack Damage
    =
Base Move Damage
× Power Modifier
× Other Combat Modifiers
```

The exact Power curve should be tuned through simulation.

For example:

```text
Power 10 → lower damage multiplier
Power 25 → moderate/high damage multiplier
Power 40 → substantially higher damage multiplier
```

The system must avoid making Power overwhelmingly dominant.

---

# 5. Speed and Action Timing

Speed does not simply mean "take more turns."

Combat uses a **shared event timeline**.

Each selected action receives an execution time based on:

```text
Action Base Time
× Speed Modifier
```

A higher Speed should generally reduce action time.

For example:

```text
Fighter A Speed = 25
Fighter B Speed = 30

A Jab       → 0.20 sec
B Jab       → 0.18 sec
```

B's jab resolves first.

If:

```text
A Jab       → 0.20 sec
B High Kick → 0.35 sec
```

A's jab resolves first.

### Important rule

A slower attack does **not automatically miss** because another attack resolves first.

If both actions are offensive and the faster attack resolves first, it **cancels** the slower attack — the slower attack never resolves. The fighter that chose the faster action effectively interrupts the slower one.

If one action is offensive and the other is a non-defensive action (e.g., Recover), the offensive attack resolves with full damage regardless of timing order.

Block and Dodge are defensive actions scheduled on the same timeline. If a defensive action resolves **before** an incoming attack, it cancels or reduces that attack. If it resolves **after**, the attack has already landed and the defense has no effect.

```text
Example — Attack vs Attack:
  A Jab       → 0.20 sec
  B High Kick → 0.35 sec

  A's jab resolves first and cancels B's kick.
  B's kick never resolves.

Example — Attack vs Block:
  A Jab       → 0.20 sec
  B Block     → 0.18 sec

  B's block resolves first and cancels A's jab.

Example — Attack vs Block (reversed timing):
  A Jab       → 0.15 sec
  B Block     → 0.25 sec

  A's jab resolves first and lands. B's block is too late.

Example — Attack vs Recover:
  A Jab       → 0.20 sec
  B Recover   → 0.10 sec (instant action)

  B recovers stamina first, but is still vulnerable.
  A's jab resolves and deals full damage.
```

This keeps the combat system predictable and extensible.

---

# 6. Stamina as a Runtime Resource

A fighter's Stamina attribute determines the fighter's starting stamina pool.

Example:

```text
Stamina attribute = 25

Starting runtime stamina = 25
```

Actions consume stamina.

Example:

| Action | Stamina Cost |
|---|---:|
| Jab | 1 |
| Cross | 2 |
| Hook | 2 |
| Uppercut | 3 |
| Low Kick | 3 |
| High Kick | 4 |
| Block | 1 |
| Dodge | 2 |
| Recover | 0 |

The exact costs should be configurable.

---

# 7. Recovery

Recovery is a scheduled action that restores stamina instantly when it resolves on the timeline.

Example:

```text
Recover action
→ +5 stamina immediately upon resolution
```

The fighter is **vulnerable** during recovery. If an opponent's attack resolves at the same time or before the recovery, the attack lands with full damage. The fighter does not gain any defensive benefit from choosing Recover.

Example:

```text
Player A action: Recover
Player B action: High Kick

B's kick resolves first (or simultaneously)
→ A takes full damage from the kick
→ A then gains +5 stamina
```

The recovery system must respect a maximum stamina equal to the fighter's Stamina attribute.

Example:

```text
Maximum Stamina = 25
Current Stamina = 22

Recover +5
→ Current Stamina = 25 (capped at maximum)
```

---

# 8. Insufficient Stamina and Forced Recovery

If the AI requests an action that costs more stamina than currently available, the action cannot execute.

Example:

```text
Current Stamina = 2
High Kick Cost = 4
```

The fighter must select an affordable fallback.

Preferred fallback hierarchy for MVP:

```text
Requested Action
      ↓
Can afford?
   ┌──┴──┐
  YES    NO
   │      │
Execute   Evaluate fallback
          │
          ├── Affordable defensive action
          ├── Affordable attack
          └── Recovery
```

If nothing useful is affordable, Recovery is forced.

The event log must record both:

```text
requested_action = high_kick
actual_action = recover
reason = insufficient_stamina
```

This is important for the battle report.

---

# 9. AI Programming Model

Players create a move loop using available actions.

Simple MVP example:

```text
1. Jab
2. Jab
3. Cross
4. Low Kick
5. High Kick
6. Recover
```

The program can repeat.

The MVP should support:

- Ordered action lists
- Repeat loop
- Action costs
- Recovery
- Basic conditional rules

Later versions can add a more sophisticated visual programming system.

---

# 10. MVP Conditional AI Rules

Conditions apply only to the player's **own fighter**. Players cannot observe opponent state through conditions; they must infer opponent behavior from their programmed strategy.

Recommended initial conditions:

```text
IF my stamina < X
    → Recover

IF my HP < X%
    → Defensive action

OTHERWISE
    → Continue programmed loop
```

The goal is to make AI programming strategic without requiring players to write code. Opponent-awareness must come from the player's strategy design, not from peeking at hidden state.

---

# 11. Example Fighter Programs

### Aggressive Fighter

```text
Jab
Cross
Hook
Uppercut
High Kick
Repeat
```

Strength:

- High damage pressure

Weakness:

- Rapid stamina consumption

---

### Defensive Fighter

```text
Block
Jab
Block
Cross
Recover
Repeat
```

Strength:

- Lower stamina consumption

Weakness:

- Lower offensive pressure

---

### Balanced Fighter

```text
Jab
Jab
Cross
Low Kick
Block
Recover
Repeat
```

---

# 12. Combat Engine ✅

The combat engine is the most important backend component. Implemented in `/workspace/combat/` as a standalone Python package.

Responsibilities:

- [x] Load fighters (via FighterSnapshot)
- [x] Validate fighter configuration (FighterAttributes)
- [x] Initialize combat state (HP, Stamina)
- [x] Execute AI programs
- [x] Calculate action timing
- [x] Manage stamina
- [x] Resolve attacks
- [x] Resolve defense
- [x] Calculate damage
- [x] Apply Toughness
- [x] Apply Power
- [x] Apply Accuracy
- [x] Apply Agility
- [x] Generate events
- [x] Detect knockout
- [x] Detect time limit
- [x] Produce final BattleResult

The combat engine is independent of the web UI.

---

# 13. Time-Based Combat Loop

The recommended combat loop:

```text
Initialize Battle
       ↓
Initialize HP
       ↓
Initialize Stamina
       ↓
Evaluate Fighter A AI
       ↓
Evaluate Fighter B AI
       ↓
Select actions
       ↓
Calculate action costs
       ↓
Calculate action execution times
       ↓
Place actions on timeline
       ↓
Resolve earliest event
       ↓
Resolve combat interaction
       ↓
Update HP / Stamina
       ↓
Generate BattleEvent
       ↓
Check KO / time limit
       ↓
Evaluate AI again
       ↓
Repeat
```

This is a scheduler/event system rather than a simple turn counter.

---

# 14. Combat Timing Example

Suppose:

```text
Fighter A
Speed = 25
Stamina = 25

Fighter B
Speed = 30
Stamina = 20
```

Both choose Jab.

```text
A Jab → 0.20 sec
B Jab → 0.18 sec
```

B resolves first.

Now:

```text
A chooses Jab
B chooses High Kick
```

If:

```text
A Jab       → 0.20 sec
B High Kick → 0.35 sec
```

A's jab resolves first.

B's kick can still resolve afterward unless an explicit rule interrupts it.

---

# 15. Combat Resolution

When an attack resolves:

```text
1. Validate attacker state
2. Validate target state
3. Determine attack outcome
4. Check defense
5. Calculate baseline damage
6. Apply Power
7. Apply Toughness
8. Apply other modifiers
9. Apply final damage
10. Update HP
11. Update stamina
12. Create BattleEvent
```

Possible outcomes:

```text
HIT
MISS
BLOCKED
DODGED
INTERRUPTED
CANCELLED
```

---

# 16. Accuracy

Accuracy affects whether an attack successfully connects.

Conceptually:

```text
Hit Chance
=
Base Action Accuracy
+ Attacker Accuracy Modifier
- Defender Evasion Modifier
```

The actual formula must be configurable.

Accuracy should not guarantee hits.

---

# 17. Agility

Agility affects evasion.

Conceptually:

```text
Dodge Chance
=
Base Dodge
+ Defender Agility Modifier
- Attacker Accuracy Modifier
```

Agility should create a meaningful alternative to simply investing heavily in Toughness.

---

# 18. Toughness

Toughness reduces incoming damage.

Conceptually:

```text
Final Damage
=
Modified Attack Damage
× Toughness Reduction
```

Toughness should have diminishing returns so that extremely high Toughness does not make a fighter nearly invulnerable.

---

# 19. Deterministic Combat

Every battle must use a server-generated seed.

Example:

```text
Battle ID: 12345
Seed: 84739201
```

Given:

```text
Same Fighter A
Same Fighter B
Same AI programs
Same configuration
Same seed
```

the result must be identical.

This is important for:

- Debugging
- Replays
- Battle verification
- Anti-cheat
- Dispute resolution
- Testing

---

# 20. Authoritative Battle Event Log

Every meaningful simulation event must be recorded during the fight.

The event log is the authoritative source for:

1. Live battle animation
2. Replay
3. Timeline
4. HP graph
5. Stamina graph
6. Fight statistics
7. AI analysis
8. Post-fight report

Do not reconstruct the battle report from only the final state.

---

# 21. BattleEvent Structure

Conceptual structure:

```text
BattleEvent
├── battle_id
├── seed
├── timestamp
├── sequence
├── fighter_id
├── target_id
├── requested_action
├── actual_action
├── action_cost
├── execution_time
├── hp_before
├── hp_after
├── stamina_before
├── stamina_after
├── result
├── base_damage
├── power_modifier
├── toughness_modifier
├── final_damage
└── reason
```

Additional fields may be added as the engine evolves.

---

# 22. Example BattleEvent

```json
{
  "battle_id": 12345,
  "seed": 84739201,
  "timestamp": 0.39,
  "sequence": 4,
  "fighter_id": "A",
  "target_id": "B",
  "requested_action": "cross",
  "actual_action": "cross",
  "action_cost": 2,
  "execution_time": 0.19,
  "hp_before": 94.0,
  "hp_after": 94.0,
  "stamina_before": 23,
  "stamina_after": 21,
  "result": "blocked",
  "base_damage": 8.0,
  "power_modifier": 1.45,
  "toughness_modifier": 0.60,
  "final_damage": 0.0,
  "reason": "target_blocking"
}
```

Forced recovery example:

```json
{
  "timestamp": 15.20,
  "sequence": 15,
  "fighter_id": "B",
  "requested_action": "high_kick",
  "actual_action": "recover",
  "action_cost": 4,
  "stamina_before": 2,
  "stamina_after": 7,
  "result": "forced_recovery",
  "reason": "insufficient_stamina"
}
```

---

# 23. Running HP and Stamina

Every event records resource values before and after execution.

Example:

```text
Fighter A:
Stamina 25 → 24

Fighter B:
HP 100 → 94
Stamina 20 → 19
```

This allows the UI to reconstruct the complete resource history without rerunning the battle.

---

# 24. Post-Fight Battle Report

The Battle Report is a core MVP feature.

It should contain:

```text
BATTLE REPORT
│
├── Result
├── Fighter Comparison
├── Combat Timeline
├── Fight Statistics
├── HP History
├── Stamina History
├── HP Graph
├── Stamina Graph
└── AI Performance
```

---

# 25. Fighter Comparison

Display:

| Attribute | Fighter A | Fighter B |
|---|---:|---:|
| Power | 25 | 15 |
| Speed | 25 | 30 |
| Stamina | 25 | 20 |
| Toughness | 15 | 10 |
| Accuracy | 10 | 15 |
| Agility | 5 | 10 |
| Result | Loss | Win |

Also show:

- Starting HP
- Starting Stamina
- Final HP
- Final Stamina
- Fight duration

---

# 26. Combat Timeline Report

Example:

| Time | Seq. | Fighter A | A HP | A Stamina | Fighter B | B HP | B Stamina | Result |
|---:|---:|---|---:|---:|---|---:|---:|---|
| 0.00s | 1 | Jab | 100 | 24 | Jab | 100 | 19 | B jab connects |
| 0.18s | 2 | — | 100 | 24 | Jab | 94 | 19 | B damage: 6 |
| 0.20s | 3 | Jab | 100 | 23 | — | 94 | 19 | A jab misses |
| 0.39s | 4 | Cross | 94 | 21 | Block | 94 | 14 | Cross blocked |
| 0.55s | 5 | — | 94 | 21 | High Kick | 94 | 15 | B kick misses |
| ... | ... | ... | ... | ... | ... | ... | ... | ... |
| 15.20s | 15 | Jab | 52 | 3 | Recover | 38 | 2 | B forced recovery |
| 20.20s | 20 | Recover | 52 | 8 | Block | 38 | 7 | Time limit |

---

# 27. Detailed Event Inspection

Players should be able to expand an individual event.

Example:

```text
0.39s — FIGHTER A: CROSS
────────────────────────────────

Action Cost:       2 stamina
Stamina:           23 → 21

Base Damage:       8
Power:             25
Power Modifier:    1.45
Modified Damage:   11.60

Defense:           Block
Damage Reduction:  60%

Final Damage:      4.64
Fighter B HP:      94 → 89.36
```

The actual formulas should come from the server-side combat configuration.

---

# 28. Fight Summary Statistics

Display:

| Statistic | Fighter A | Fighter B |
|---|---:|---:|
| Result | Loss | Win |
| Final HP | 0 | 18 |
| Final Stamina | 7 | 4 |
| Damage Dealt | 112 | 137 |
| Damage Taken | 137 | 112 |
| Attacks Attempted | 48 | 61 |
| Attacks Landed | 27 | 35 |
| Attacks Missed | 21 | 26 |
| Blocks | 8 | 12 |
| Dodges | 3 | 7 |
| Recoveries | 2 | 3 |
| Forced Recoveries | 0 | 1 |
| Fight Duration | 42.6 sec | 42.6 sec |

---

# 29. HP Graph

The report should show HP over combat time.

Conceptually:

```text
HP
100 ┤ A───────────────╲
 90 ┤                  ╲
 80 ┤                   ╲────
 70 ┤                         ╲
 60 ┤                           ╲
 50 ┤                             ╲
 40 ┤ B────────────────────╲
 30 ┤                       ╲──────
 20 ┤
 10 ┤
  0 ┼────────────────────────────────
     0    5    10    15    20 sec
```

The actual graph must use event timestamps and HP values.

---

# 30. Stamina Graph

```text
Stamina
25 ┤ A────╲
20 ┤       ╲────╲
15 ┤             ╲──────╲
10 ┤                    ╲────
 5 ┤ B────╲                    ╲
 0 ┤       ╲────────────────────
   ┼──────────────────────────────
     0    5    10    15    20 sec
```

This makes stamina management visible.

---

# 31. AI Performance Report

Example:

```text
AI PERFORMANCE

Jab
  Attempted: 18
  Landed:    11
  Accuracy:  61%

Cross
  Attempted: 10
  Landed:     7
  Accuracy:   70%

High Kick
  Attempted:  6
  Landed:     2
  Accuracy:   33%

Recover
  Used: 2
```

Stamina analysis:

```text
Starting Stamina:     25
Minimum Stamina:       1
Ending Stamina:        7
Stamina Spent:        43
Stamina Recovered:    25
Forced Recoveries:     0
```

This should help players identify inefficient AI programming.

---

# 32. Battle Replay

Replay uses the authoritative event log.

The replay system should not independently recalculate combat.

Playback:

```text
BattleEvent 1
    ↓
Update UI
    ↓
Wait until next timestamp
    ↓
BattleEvent 2
    ↓
Update UI
    ↓
...
```

MVP controls:

- Play
- Pause
- Restart
- Playback speed
- Timeline seek

---

# 33. Battle Database ✅

### Battles

```text
battles
-------
id
fighter_a_id
fighter_b_id
winner_id
loser_id
seed
status
ending_reason
duration
final_hp_a
final_hp_b
final_stamina_a
final_stamina_b
event_count
rating_change_a
created_at
```

Indexes: `fighter_a_id`, `fighter_b_id`, `created_at`

### Battle Events

```text
battle_events
-------------
id
battle_id
seed
sequence
timestamp
fighter_id
target_id
requested_action
actual_action
action_cost
execution_time
hp_before
hp_after
stamina_before
stamina_after
result
base_damage
power_modifier
toughness_modifier
final_damage
reason
```

Indexes: `(battle_id, sequence)`, `(battle_id, timestamp)`

---

# 34. User / Fighter Database

### Users

```text
users
-----
id
username
email
password_hash
created_at
```

### Fighters

```text
fighters
--------
id
owner_id
name
description
status
power
speed
stamina
toughness
accuracy
agility
max_hp
created_at
updated_at
```

### Fighter Actions

```text
fighter_actions
---------------
id
fighter_id
sequence
action_id
condition_id
condition_value
```

### Actions

```text
actions
-------
id
name
category
base_damage
stamina_cost
base_execution_time
accuracy_modifier
damage_type
enabled
```

---

# 35. Fighter HP

For MVP, use a configurable base HP.

Example:

```text
Base HP = 100
```

Maximum HP is calculated as:

```text
Max HP = Base HP + Toughness
```

Example:

```text
Base HP    = 100
Toughness  = 15
Max HP     = 115
```

This gives Toughness a dual purpose: reducing incoming damage **and** increasing the fighter's health pool. The rule is consistent and server-controlled.

---

# 36. Action Library

Initial action set:

### Offensive

- Jab
- Cross
- Hook
- Uppercut
- Low Kick
- High Kick

### Defensive

- Block
- Dodge

### Utility

- Recover

Each action should have:

```text
Name
Category
Stamina Cost
Base Damage
Base Execution Time
Accuracy Modifier
Defensive Interaction
Animation Identifier
Enabled/Disabled
```

---

# 37. MVP Action Cost Examples

| Action | Cost | Relative Timing | Damage |
|---|---:|---:|---:|
| Jab | 1 | Very Fast | Low |
| Cross | 2 | Fast | Medium |
| Hook | 2 | Medium | Medium |
| Uppercut | 3 | Medium | High |
| Low Kick | 3 | Medium | Medium |
| High Kick | 4 | Slow | High |
| Block | 1 | Fast | — |
| Dodge | 2 | Fast | — |
| Recover | 0 | Instant | — |

These are starting balance values, not final values.

---

# 38. Web Platform Architecture

Recommended MVP architecture:

```text
Browser
   │
   ├── Fighter Builder
   ├── AI Programmer
   ├── Fighter Browser
   ├── Challenge UI
   ├── Battle Viewer
   ├── Replay
   └── Battle Report
          │
          ▼
      REST API
          │
          ▼
    Combat Engine
          │
          ▼
    SQLite Database
```

The combat engine must be server-authoritative.

---

# 39. Recommended MVP Technology

A practical stack:

### Frontend

- React
- Vite
- TypeScript
- HTML/CSS
- Charting library for HP/Stamina graphs

### Backend

- Python
- FastAPI
- Pydantic
- Dedicated combat engine module

### Database

- SQLite (single-container MVP; PostgreSQL later if needed)

### Deployment

- Docker Compose for development
- Nginx or a simple reverse proxy for production

The combat engine should remain independent of FastAPI request handling.

---

# 40. Authentication

MVP requirements:

- Registration
- Login
- Logout
- Session/token authentication
- Protected fighter management
- Protected AI-program editing

Players can only modify fighters they own.

---

# 41. Fighter Builder

Screen:

```text
Create Fighter
────────────────────────

Name: [________________]

Power       [25]  ██████████
Speed       [25]  ██████████
Stamina     [25]  ██████████
Toughness   [15]  ██████
Accuracy    [ 5]  ██
Agility     [ 5]  ██

TOTAL: 100 / 100

[Save Fighter]
```

Validation:

```text
Total must equal 100
No attribute below minimum
No attribute above maximum
```

---

# 42. AI Programmer UI

MVP list editor:

```text
PROGRAM

1. Jab             [↑] [↓] [Delete]
2. Jab             [↑] [↓] [Delete]
3. Cross           [↑] [↓] [Delete]
4. Low Kick        [↑] [↓] [Delete]
5. High Kick       [↑] [↓] [Delete]
6. Recover         [↑] [↓] [Delete]

[+ Add Action]

[Repeat Program]
```

Later versions can replace this with a visual node/flow editor.

---

# 43. Fighter Validation

Before publishing:

- Exactly 100 attribute points.
- Valid action list.
- Valid action references.
- Valid conditions.
- No disabled actions.
- No invalid stamina costs.
- Program length within configured limit.
- No malformed AI rules.

The server must revalidate everything even if the client already validates it.

---

# 44. Challenge System ✅

MVP:

```text
Fighter Browser
      ↓
Select Fighter
      ↓
Challenge
      ↓
Battle Created
      ↓
Server Simulation
      ↓
Battle Result
```

Implemented via `POST /battles/challenge`. Both fighters must be published.

Challenge restrictions:

- [x] Cannot fight an unpublished fighter.
- [x] Cannot challenge your own fighter.
- [ ] Cannot modify a fighter while a battle is using a frozen version. (MVP allows editing; snapshots capture state at battle time)
- [x] Both fighters use immutable battle snapshots.

---

# 45. Fighter Snapshotting ✅

When a battle begins, create a snapshot of:

```text
Attributes
AI program
Action definitions
Combat configuration version
Random seed
```

Implemented in `backend/app/routers/battles.py` via `_build_snapshot()`. Snapshots are created at battle time but not persisted to a separate table (they are derived from immutable fighter data at the time of challenge). Historical battles are preserved via the stored BattleEventRecord log.

---

# 46. Battle Result ✅

A BattleResult is stored in the `battles` table and includes:

```text
battle_id
fighter_a
fighter_b
winner
loser
duration
ending_reason
final_hp_a
final_hp_b
final_stamina_a
final_stamina_b
seed
event_count
```

Ending reasons:

```text
KO
TIME_LIMIT
DRAW
SYSTEM_ABORT
```

---

# 47. Ratings and Leaderboard ✅ (Elo backend)

MVP uses Elo.

Starting rating: **1500** for all new fighters.

K-factor: **32** (standard for initial placement; can be reduced as fighter fight counts grow).

After each rated battle:

```text
Winner rating increases
Loser rating decreases
```

Elo calculation is implemented in `backend/app/routers/battles.py` and runs automatically on challenge completion.

Display (Phase 12 frontend):

```text
Rank
Fighter
Owner
Rating
Wins
Losses
Win Rate
```

Do not expose hidden combat calculations that could facilitate cheating.

---

# 48. Match History

Each player should see:

```text
My Battles

Opponent       Result    Rating Change    Date
------------------------------------------------
SpeedDemon     WIN       +18              Today
IronMike       LOSS      -14              Yesterday
KickMaster     WIN       +11              ...
```

Clicking a battle opens its report/replay.

---

# 49. Security and Anti-Cheat

Server must own:

- Fighter validation
- Attribute validation
- AI validation
- Action costs
- Damage formulas
- Speed formulas
- Random seed
- Battle simulation
- Battle results
- Rating calculations

Never trust client-submitted:

```text
Damage
HP
Stamina
Hit/Miss
Winner
Rating
```

---

# 50. Determinism and Testing

Tests should verify:

### Unit Tests

- Attribute total validation
- Action cost validation
- Stamina consumption
- Recovery
- Forced recovery
- Power calculation
- Toughness calculation
- Accuracy
- Agility
- Speed timing

### Combat Tests

- Jab vs Jab
- Fast vs slow action
- Attack vs Block
- Attack vs Dodge
- Insufficient stamina
- Forced recovery
- Knockout
- Time limit
- Same seed = same result

### Report Tests

- Event log correctly generated
- HP history correct
- Stamina history correct
- Damage totals correct
- Hit/miss totals correct
- Recovery totals correct
- Graph data correct
- Replay follows event timestamps

---

# 51. Balance Simulation

Before opening PvP widely, run automated simulations.

Examples:

```text
1000 battles:
Power-heavy vs Speed-heavy
Power-heavy vs Stamina-heavy
Speed-heavy vs Toughness-heavy
Balanced vs specialized
```

Measure:

- Win rate
- Average fight duration
- Average stamina usage
- Average damage
- Average hits
- Forced recovery frequency

Goal:

No single attribute distribution should dominate the meta.

---

# 52. MVP Development Phases

### Progress Tracker

| Phase | Status | Tests |
|---|---|---|
| Phase 1 — Combat Engine | ✅ Complete | 43 passing |
| Phase 2 — Project Foundation | ✅ Complete | 1 passing |
| Phase 3 — Authentication | ✅ Complete | 9 passing |
| Phase 4 — Fighter Builder | ✅ Complete | 13 passing |
| Phase 5 — Action Library | ✅ Complete | — |
| Phase 6 — AI Programmer | ✅ Complete | — |
| Phase 7 — Challenge / Battle API | ✅ Complete | 15 passing |
| Phase 8 — Battle UI | ✅ Complete | — |
| Phase 9 — Replay | ✅ Complete | — |
| Phase 10 — Post-Fight Report | ✅ Complete | — |
| Phase 11 — Fighter Discovery | ✅ Complete | — |
| Phase 12 — Rating | ✅ Complete | — |

**Total backend tests: 38 passing**

---

## Phase 1 — Combat Engine (Standalone) ✅

- [x] Combat engine module (no web framework dependency)
- [x] Fighter snapshot data structure
- [x] Combat state initialization (HP, Stamina)
- [x] AI program evaluator
- [x] Action scheduler / timeline
- [x] Speed timing
- [x] Power damage calculation
- [x] Toughness mitigation
- [x] Accuracy hit probability
- [x] Agility evasion
- [x] Block resolution
- [x] Dodge resolution
- [x] Recovery action
- [x] Forced recovery (insufficient stamina)
- [x] KO detection
- [x] Time limit detection
- [x] Deterministic seed (PRNG)
- [x] BattleEvent generation
- [x] BattleResult production
- [x] Hardcoded test fighters for validation
- [x] Unit tests for all combat mechanics (43 tests)
- [x] Determinism tests (same seed = same result)

## Phase 2 — Project Foundation ✅

- [x] Repository setup
- [ ] Docker Compose (deferred to production)
- [x] Frontend scaffold (Vite + React + TypeScript)
- [x] FastAPI backend scaffold
- [x] SQLite database setup
- [x] Environment configuration
- [x] CI/test setup

## Phase 3 — Authentication ✅

- [x] Registration
- [x] Login
- [x] Logout (client-side token clear)
- [x] Protected routes (JWT dependency)
- [x] User model

## Phase 4 — Fighter Builder ✅

- [x] Fighter model
- [x] 100-point allocator (frontend)
- [x] Attribute validation (server + client)
- [x] Fighter CRUD
- [x] Publish/unpublish

## Phase 5 — Action Library ✅

- [x] Action model
- [x] Initial action definitions (Jab, Cross, Hook, Uppercut, Low Kick, High Kick, Block, Dodge, Recover)
- [x] Stamina costs
- [x] Base damage
- [x] Base execution times
- [x] Action validation

## Phase 6 — AI Programmer ✅

- [x] Ordered move list
- [x] Add/remove actions
- [x] Reorder actions (via sequence numbers)
- [x] Repeat loop
- [ ] Basic conditions (own stamina, own HP) — combat engine supports it, UI not yet built
- [x] Program validation (server-side)

## Phase 7 — Challenge / Battle API ✅

- [x] Create battle (POST /battles/challenge)
- [x] Validate snapshots (both fighters must be published)
- [x] Run server-side simulation
- [x] Store BattleResult
- [x] Store BattleEvents
- [x] Battle history (GET /battles)
- [x] Self-challenge prevention
- [x] Published fighter discovery (GET /battles/published/list)
- [x] Elo rating updates (K=32)
- [x] Determinism tests

## Phase 8 — Battle UI ✅

- [x] Fighter panels (name, HP bar, stamina bar, last action)
- [x] HP bars (animated CSS transitions)
- [x] Stamina bars (animated CSS transitions)
- [x] Current action (shown per-fighter in panel)
- [x] Event feed (expandable timeline with result badges)
- [x] CSS transition animations (HP/stamina bar transitions, active event highlight)
- [x] Timeline (progress bar, event counter, timestamp display)
- [x] Challenge page (browse published fighters, select attacker, initiate battle)
- [x] Battle replay controls (play, pause, restart, speed selector)
- [x] Battle history on dashboard
- [x] Detailed event inspection (expand for damage breakdown)
- [x] Post-battle summary (final HP, stamina, rating change)

## Phase 9 — Replay ✅

- [x] Event-log playback (replays stored BattleEvents with real-time delays)
- [x] Pause
- [x] Resume (Play continues from current position)
- [x] Restart (returns to start)
- [x] Speed control (0.5x, 1x, 2x, 4x)
- [x] Timeline seek (click progress bar to jump to any event)
- [x] Step forward / step backward (precise single-event control)
- [x] Double-click event to seek to that point
- [x] Ctrl+click event to seek
- [x] Visual event markers on timeline (hits green, KO red)

## Phase 10 — Post-Fight Report ✅

- [x] Result summary (winner banner, ending reason, rating change)
- [x] Fighter comparison table (final HP, final stamina, min HP, min stamina, duration, rating)
- [x] Combat timeline (existing event feed, integrated into report)
- [x] Running HP (HP bars with CSS transitions during replay)
- [x] Running stamina (stamina bars with CSS transitions during replay)
- [x] Detailed event inspection (expandable events with damage breakdown)
- [x] Fight statistics (damage dealt/taken, attacks landed/missed, blocks, dodges, recoveries, forced recoveries)
- [x] AI action performance (per-action attempted/landed counts for both fighters)
- [x] Stamina efficiency (damage dealt per stamina spent)
- [x] HP graph (SVG line graph, both fighters overlaid)
- [x] Stamina graph (SVG line graph, both fighters overlaid)
- [x] Minimum HP/stamina per fighter

## Phase 11 — Fighter Discovery ✅

- [x] Public fighter list (browse all published fighters)
- [x] Search (by name, server-side)
- [x] Pagination (12 per page, prev/next controls)
- [x] Fighter profile page (attributes, stats, description, recent battles)
- [x] Challenge button (select attacker, challenge from profile)
- [x] Fighter cards (attribute bars, rating, W/L)
- [x] Navigation links (Dashboard → Discover, Discovery → Profile, Profile → back)

## Phase 12 — Rating ✅

- [x] Elo (K=32, starting rating 1500) — implemented in Phase 7
- [x] Win/loss record — stored on Fighter model
- [x] Leaderboard (paginated, ranked by rating)
- [x] Rating history (per-fighter SVG graph + battle table)

## Post-MVP Enhancements

### 2D Stick Figure Replay ✅

- [x] Canvas-based stick figure rendering (head, body, arms, legs)
- [x] Action-specific poses: jab, cross, hook, uppercut, low_kick, high_kick, block, dodge, recover
- [x] Hit/miss/dodge/block reaction poses for defender
- [x] Smooth pose transitions via lerp interpolation
- [x] Fighter flash red on hit
- [x] Floating damage numbers and result text (BLOCKED, DODGED, MISS, +5 STA)
- [x] Hit particles (orange/red sparks), block particles (blue sparks)
- [x] HP bars and stamina bars above fighters
- [x] Fighter names and last action labels
- [x] Winner banner overlay
- [x] Dark background with ground line and grid

---

# 53. Suggested MVP UI Pages

```text
/
├── Login
├── Register
├── Dashboard
├── My Fighters
├── Create Fighter
├── Edit Fighter
├── Program AI
├── Fighter Browser
├── Fighter Profile
├── Challenge
├── Live Battle
├── Battle Replay
├── Battle Report
├── Match History
└── Leaderboard
```

---

# 54. Post-Fight Battle Report UX

Recommended report layout:

```text
┌───────────────────────────────────────────────────────┐
│                    BATTLE REPORT                     │
│                                                       │
│       FIGHTER A              FIGHTER B               │
│       Iron Mike              Speed Demon             │
│                                                       │
│                    WINNER: B                          │
├───────────────────────────────────────────────────────┤
│ HP / STAMINA SUMMARY                                  │
├───────────────────────────────────────────────────────┤
│                                                       │
│  HP GRAPH                                              │
│                                                       │
├───────────────────────────────────────────────────────┤
│  STAMINA GRAPH                                         │
│                                                       │
├───────────────────────────────────────────────────────┤
│ COMBAT TIMELINE                                       │
│                                                       │
│ 00.18  B Jab       HIT       A HP 100 → 94            │
│ 00.20  A Jab       MISS                                │
│ 00.39  A Cross     BLOCKED                             │
│ ...                                                   │
├───────────────────────────────────────────────────────┤
│ FIGHT STATISTICS                                      │
├───────────────────────────────────────────────────────┤
│ AI PERFORMANCE                                        │
├───────────────────────────────────────────────────────┤
│ [REPLAY]       [EDIT MY FIGHTER]       [REMATCH]      │
└───────────────────────────────────────────────────────┘
```

The report should encourage a direct loop back into fighter editing.

---

# 55. MVP Acceptance Criteria

A battle is complete only when the server produces:

```text
BattleResult
+
Complete BattleEvent Log
+
Final Fighter States
+
Aggregated Statistics
+
Replayable Timeline
+
Post-Fight Report
```

A player must be able to:

```text
Register
   ↓
Create Fighter
   ↓
Allocate 100 Points
   ↓
Program AI
   ↓
Publish Fighter
   ↓
Find Opponent
   ↓
Challenge
   ↓
Watch Battle
   ↓
Observe HP / Stamina
   ↓
View Battle Report
   ↓
Inspect Individual Events
   ↓
View HP Graph
   ↓
View Stamina Graph
   ↓
Analyze AI Performance
   ↓
Replay
   ↓
Modify Fighter
   ↓
Fight Again
```

---

# 56. Definition of Done for the Combat Engine ✅

The combat engine is MVP-complete when:

- [x] Two valid fighters can fight without frontend intervention.
- [x] All combat is server-authoritative.
- [x] Same seed produces the same result.
- [x] Speed affects action timing.
- [x] Action costs consume stamina.
- [x] Recovery restores stamina.
- [x] Insufficient stamina triggers a valid fallback.
- [x] Power affects damage.
- [x] Toughness reduces damage.
- [x] Accuracy affects hit probability.
- [x] Agility affects evasion.
- [x] Block is resolved.
- [x] Dodge is resolved.
- [x] KO is detected.
- [x] Time limit is detected.
- [x] Every meaningful event is logged.
- [x] Final results are derived from the simulation.
- [x] The complete fight can be replayed from the event log.

---

# 57. Definition of Done for the Battle Report

Backend data available (stored in DB via Phase 7):
- [x] Winner/loser stored
- [x] Fighter attributes stored (via snapshots)
- [x] Starting and final HP stored
- [x] Starting and final stamina stored
- [x] Complete event timeline stored
- [x] Running HP available from events
- [x] Running stamina available from events
- [x] Attack results stored per event
- [x] Damage stored per event
- [x] Blocks/dodges stored per event
- [x] Recoveries stored per event
- [x] Forced recoveries stored per event
- [x] Individual events can be inspected via API

Frontend display (Phase 10):
- [x] HP graph shown
- [x] Stamina graph shown
- [x] AI action statistics shown
- [x] Stamina efficiency shown
- [x] Replay can be launched from the report
- [ ] Player can return directly to fighter editing

---

# 58. Recommended Initial MVP Scope

To keep the first release achievable, the initial action library should remain small.

Recommended first release:

```text
Jab
Cross
Hook
Uppercut
Low Kick
High Kick
Block
Dodge
Recover
```

Recommended initial attributes:

```text
Power
Speed
Stamina
Toughness
Accuracy
Agility
```

Recommended initial AI:

```text
Ordered action loop
+
Repeat
+
Basic stamina condition
+
Basic opponent-state condition
```

Recommended initial battle rules:

```text
1 vs 1
Single round
Fixed maximum duration
Server simulation
Deterministic seed
No equipment
No special abilities
No teams
No tournaments
No betting
```

---

# 59. Features Deferred Until After MVP

Do not implement initially:

- Complex animation (MVP uses CSS transitions only)
- Character customization
- Equipment
- Weapons
- Special abilities
- Multiple rounds
- Weight classes
- Teams
- Tournaments
- Spectator mode
- Live PvP control
- Marketplace
- Fighter trading
- Betting
- Guilds
- Advanced neural-network training
- User-written programming code
- Complex visual scripting
- Mobile native app
- Rate limiting / matchmaking constraints (deferred to production)

The MVP should prove that the **fighter-building + AI programming + simulation + analysis** loop is fun.

---

# 60. Future Expansion

After the MVP is validated, possible additions include:

### More sophisticated AI

```text
IF opponent repeats same attack
    → counter

IF opponent stamina low
    → pressure

IF own stamina low
    → disengage

IF health critically low
    → defensive mode
```

### Advanced Programming

Visual nodes:

```text
START
  ↓
Check Stamina
  ↓
Check Opponent State
  ↓
Choose Action
  ↓
Execute
  ↓
Loop
```

### More Combat Mechanics

- Combos
- Counters
- Interrupts
- Knockdowns
- Critical hits
- Body/head targeting
- Multiple rounds
- Weight classes
- Special moves

### Competitive Features

- Seasons
- Tournaments
- Leagues
- Rankings
- Achievements
- Fighter statistics
- Matchmaking

---

# 61. Key Architectural Principle

The most important architecture decision for this project is:

> **The combat engine produces an immutable, authoritative event stream.**

Everything else consumes that stream.

```text
                    ┌───────────────┐
                    │ Combat Engine │
                    └───────┬───────┘
                            │
                            ▼
                    BattleEvent Log
                            │
          ┌─────────────────┼─────────────────┐
          │                 │                 │
          ▼                 ▼                 ▼
     Live Battle         Replay          Battle Report
          │                 │                 │
          ▼                 ▼                 ▼
       Animation         Timeline       Graphs/Stats

```

This avoids having separate logic for:

- live combat,
- replay,
- reporting,
- graphs,
- statistics.

It also makes historical battles reproducible and auditable.

---

# 62. Final MVP Gameplay Loop

The complete intended player experience is:

```text
                    PLAYER
                       │
                       ▼
                Create Fighter
                       │
                       ▼
             Allocate 100 Points
                       │
                       ▼
               Program AI Loop
                       │
                       ▼
                   Publish
                       │
                       ▼
              Find Opponent
                       │
                       ▼
                  Challenge
                       │
                       ▼
             Server Creates Snapshot
                       │
                       ▼
              Deterministic Battle
                       │
                       ▼
              Timeline Scheduler
                       │
             ┌─────────┴─────────┐
             ▼                   ▼
         Fighter A            Fighter B
         AI selects           AI selects
         action               action
             │                   │
             └─────────┬─────────┘
                       ▼
                Resolve Event
                       │
                       ▼
              HP / Stamina Update
                       │
                       ▼
                 BattleEvent
                       │
                       ▼
                 Repeat / KO
                       │
                       ▼
                 Battle Result
                       │
                       ▼
               Post-Fight Report
                       │
          ┌────────────┼────────────┐
          ▼            ▼            ▼
        Replay       Analyze      Statistics
          │            │            │
          └────────────┼────────────┘
                       ▼
                 Improve AI
                       │
                       ▼
                   Rematch
```

The resulting game is fundamentally a **strategy and AI programming game**, where the player's skill comes from designing the fighter's attributes, managing stamina economics, choosing action sequences, and creating AI rules that exploit the opponent's weaknesses.
