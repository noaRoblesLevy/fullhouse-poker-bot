# Fullhouse poker bot

No-limit Texas Hold'em bot in Python, built from scratch for the Fullhouse 2027 hackathon (London).

## Design

The 2027 format has not been announced yet and the organisers have said it will change.
The Season 1 engine ([uzlez/fullhouse-engine](https://github.com/uzlez/fullhouse-engine)) is used as a local test environment, not as a fixed target:

- The strategy only works with its own objects (`Card`, `GameState`, `Action`), never with the engine's raw dict.
- Everything that knows the competition format lives in a single adapter module.
- Table size, stacks, blinds and time limits come from the game state or one config, never hardcoded.

## Run the tests

```
.venv\Scripts\python -m pytest
```

## Roadmap

| # | Milestone | Status |
|---|---|---|
| 1 | Cards and deck | done |
| 2 | Hand evaluator (verified against `treys`) | done |
| 3 | Local test environment (Season 1 engine + reference bots) | done |
| 4 | First bot + format adapter | |
| 5 | Monte Carlo equity against 1 to 5 opponents | |
| 6 | Position-aware preflop, pot odds and EV | |
| 7 | Bet sizing and bluffing | |
| 8 | Opponent modeling | |
| 9 | Speed and robustness | |
| 10 | 2027 format + tuning | |
