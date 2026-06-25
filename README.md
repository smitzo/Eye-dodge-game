# Fling Fortress

Fling Fortress is an Angry Birds-inspired Pygame arcade game. Pull the slingshot, launch birds into block towers, knock out every target, and survive increasingly difficult stages.

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python3 -m fling_fortress
```

You can also run the compatibility launcher:

```bash
python3 game1.py
```

## Controls

- Aim: click and drag from the slingshot
- Launch: release the mouse
- Activate bird power: `Space`
- Restart level: `R`
- Next level after clear: `Enter` or click
- Quit: `Esc`

## Birds

- **Red**: balanced bird with dependable damage.
- **Blue**: splits into three smaller birds in flight.
- **Bomb**: explodes with area damage.
- **Dash**: surges forward when powered.
- **Tank**: heavy wall breaker with stronger impact.

## Difficulty

Each cleared level increases the pressure:

- More targets appear in the fortress.
- Blocks gain health and structures vary between tower, pyramid, bridge, stair, castle, and scatter layouts.
- Wind becomes stronger and changes direction.
- Shot count tightens as the level climbs.
- Targets score more when cleared quickly.

Levels are generated procedurally, so the game keeps going as long as you keep clearing fortresses.

## Checks

```bash
scripts/check.sh
```
