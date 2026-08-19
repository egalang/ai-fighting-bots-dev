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

It may still resolve later unless:

- the attacker is knocked out;
- an explicit interrupt rule cancels it;
- the action becomes invalid;
- its timing window expires;
- a specific attack interaction interrupts it.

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

Recovery restores stamina over time.

Example:

```text
Recover for 5 seconds
→ +5 stamina
```

The recovery system must respect a maximum stamina equal to the fighter's Stamina attribute.

Example:

```text
Maximum Stamina = 25
Current Stamina = 22

Recover +5
→ Current Stamina = 25
```

Recovery should therefore not allow stamina to exceed the fighter's maximum.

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

Recommended initial conditions:

```text
IF stamina < X
    → Recover

IF opponent HP < X%
    → Aggressive action

IF opponent is attacking
    → Block / Dodge

IF opponent is blocking
    → Low Kick / alternative attack

OTHERWISE
    → Continue programmed loop
```

The goal is to make AI programming strategic without requiring players to write code.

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

# 12. Combat Engine

The combat engine is the most important backend component.

Responsibilities:

- Load fighters
- Validate fighter configuration
- Initialize combat state
- Execute AI programs
- Calculate action timing
- Manage stamina
- Resolve attacks
- Resolve defense
- Calculate damage
- Apply Toughness
- Apply Power
- Apply Accuracy
- Apply Agility
- Generate events
- Detect knockout
- Detect time limit
- Produce final BattleResult

The combat engine should be independent of the web UI.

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

# 33. Battle Database

### Battles

```text
battles
-------
id
fighter_a_id
fighter_b_id
winner_id
seed
status
duration
started_at
completed_at
created_at
```

### Battle Events

```text
battle_events
-------------
id
battle_id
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

Recommended indexes:

```text
battle_id
battle_id + sequence
battle_id + timestamp
```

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

Optionally allow Toughness or another configured attribute to modify maximum HP later.

The important requirement is that the rule is consistent and server-controlled.

---

# 36. Action Library

Initial action set:

### Offensive

- Jab
- Cross
- Left Hook
- Right Hook
- Left Uppercut
- Right Uppercut
- Low Kick
- Body Kick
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
| Recover | 0 | 5 sec | — |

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
       Database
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

- PostgreSQL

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

# 44. Challenge System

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

Challenge restrictions:

- Cannot fight unpublished fighter.
- Cannot challenge own fighter unless explicitly allowed.
- Cannot modify a fighter while a battle is using a frozen version.
- Both fighters must use immutable battle snapshots.

---

# 45. Fighter Snapshotting

When a battle begins, create a snapshot of:

```text
Attributes
AI program
Action definitions
Combat configuration version
Random seed
```

This prevents later fighter edits from changing historical battles.

---

# 46. Battle Result

A BattleResult should include:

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

# 47. Ratings and Leaderboard

MVP can use Elo.

After each rated battle:

```text
Winner rating increases
Loser rating decreases
```

Display:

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

## Phase 1 — Project Foundation

- [ ] Repository setup
- [ ] Docker Compose
- [ ] Frontend scaffold
- [ ] FastAPI backend
- [ ] PostgreSQL
- [ ] Environment configuration
- [ ] CI/test setup

## Phase 2 — Authentication

- [ ] Registration
- [ ] Login
- [ ] Logout
- [ ] Protected routes
- [ ] User model

## Phase 3 — Fighter Builder

- [ ] Fighter model
- [ ] 100-point allocator
- [ ] Attribute validation
- [ ] Fighter CRUD
- [ ] Publish/unpublish

## Phase 4 — Action Library

- [ ] Action model
- [ ] Initial action definitions
- [ ] Stamina costs
- [ ] Base damage
- [ ] Base execution times
- [ ] Action validation

## Phase 5 — AI Programmer

- [ ] Ordered move list
- [ ] Add/remove actions
- [ ] Reorder actions
- [ ] Repeat loop
- [ ] Basic conditions
- [ ] Program validation

## Phase 6 — Combat Engine

- [ ] Combat state
- [ ] HP
- [ ] Stamina
- [ ] Action scheduler
- [ ] Speed timing
- [ ] Power damage
- [ ] Toughness mitigation
- [ ] Accuracy
- [ ] Agility
- [ ] Block
- [ ] Dodge
- [ ] Recovery
- [ ] Forced recovery
- [ ] KO
- [ ] Time limit
- [ ] Deterministic seed
- [ ] BattleEvent generation

## Phase 7 — Challenge / Battle API

- [ ] Create battle
- [ ] Validate snapshots
- [ ] Run server-side simulation
- [ ] Store BattleResult
- [ ] Store BattleEvents
- [ ] Battle history

## Phase 8 — Battle UI

- [ ] Fighter panels
- [ ] HP bars
- [ ] Stamina bars
- [ ] Current action
- [ ] Event feed
- [ ] Basic animation
- [ ] Timeline

## Phase 9 — Replay

- [ ] Event-log playback
- [ ] Pause
- [ ] Resume
- [ ] Restart
- [ ] Speed control
- [ ] Timeline seek

## Phase 10 — Post-Fight Report

- [ ] Result summary
- [ ] Fighter comparison
- [ ] Combat timeline
- [ ] Running HP
- [ ] Running stamina
- [ ] Detailed event inspection
- [ ] Damage statistics
- [ ] Hit/miss statistics
- [ ] Block/dodge statistics
- [ ] Recovery statistics
- [ ] Forced recovery statistics
- [ ] HP graph
- [ ] Stamina graph
- [ ] AI action statistics
- [ ] Stamina efficiency
- [ ] Minimum HP/stamina

## Phase 11 — Fighter Discovery

- [ ] Public fighter list
- [ ] Search
- [ ] Pagination
- [ ] Fighter profile
- [ ] Challenge button

## Phase 12 — Rating

- [ ] Elo
- [ ] Win/loss record
- [ ] Leaderboard
- [ ] Rating history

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

# 56. Definition of Done for the Combat Engine

The combat engine is MVP-complete when:

- [ ] Two valid fighters can fight without frontend intervention.
- [ ] All combat is server-authoritative.
- [ ] Same seed produces the same result.
- [ ] Speed affects action timing.
- [ ] Action costs consume stamina.
- [ ] Recovery restores stamina.
- [ ] Insufficient stamina triggers a valid fallback.
- [ ] Power affects damage.
- [ ] Toughness reduces damage.
- [ ] Accuracy affects hit probability.
- [ ] Agility affects evasion.
- [ ] Block is resolved.
- [ ] Dodge is resolved.
- [ ] KO is detected.
- [ ] Time limit is detected.
- [ ] Every meaningful event is logged.
- [ ] Final results are derived from the simulation.
- [ ] The complete fight can be replayed from the event log.

---

# 57. Definition of Done for the Battle Report

- [ ] Winner/loser shown.
- [ ] Fighter attributes shown.
- [ ] Starting and final HP shown.
- [ ] Starting and final stamina shown.
- [ ] Timeline shown.
- [ ] Running HP shown.
- [ ] Running stamina shown.
- [ ] Attack results shown.
- [ ] Damage shown.
- [ ] Blocks/dodges shown.
- [ ] Recoveries shown.
- [ ] Forced recoveries shown.
- [ ] HP graph shown.
- [ ] Stamina graph shown.
- [ ] AI action statistics shown.
- [ ] Stamina efficiency shown.
- [ ] Individual events can be inspected.
- [ ] Replay can be launched from the report.
- [ ] Player can return directly to fighter editing.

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

- Complex animation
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
