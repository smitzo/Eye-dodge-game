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
- Restart level: `R`
- Next level after clear: `Enter` or click
- Quit: `Esc`

## Difficulty

Each cleared level increases the pressure:

- More targets appear in the fortress.
- Blocks gain health and structures get wider.
- Wind becomes stronger and changes direction.
- Shot count tightens as the level climbs.
- Targets score more when cleared quickly.

## Checks

```bash
scripts/check.sh
```
