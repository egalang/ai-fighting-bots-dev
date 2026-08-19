# Combat Engine

Implement the authoritative combat engine here.

Core concepts:

- Fighter attributes
- Action definitions
- AI program
- Stamina economy
- Speed-based timing
- Power-based damage
- Toughness mitigation
- Accuracy
- Agility
- Block
- Dodge
- Recovery
- Forced recovery
- Deterministic random seed
- BattleEvent
- BattleResult

The engine should not depend on FastAPI or React.

Recommended initial modules:

```text
combat/
├── models.py
├── actions.py
├── attributes.py
├── ai.py
├── scheduler.py
├── resolver.py
├── damage.py
├── stamina.py
├── battle.py
├── events.py
└── tests/
```
