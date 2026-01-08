# Eye Dodge Arcade

Eye Dodge Arcade is a polished Python/Pygame dodge game built around five compact arcade modes. It keeps the original eye-dodge idea, but turns it into a reliable desktop game with menus, levels, scoring, and local high scores.

## Quick Start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python -m eye_dodge
```

For webcam eye, hand, and finger gesture controls, install the optional sensor extras:

```bash
pip install -e ".[sensors]"
```

You can also launch the compatibility entrypoint:

```bash
python game1.py
```

## Controls

- Move: `WASD`, arrow keys, or mouse
- Dash: `Space`
- Select / confirm: `Enter` or click
- Pause: `P`
- Back: `Esc`

## Game Modes

The arcade includes five score-focused subgames with escalating levels:

- **Classic Rain**: dodge falling watcher eyes and collect focus shards.
- **Peripheral Sweep**: survive sweeping side scanners and timed lanes.
- **Blink Gates**: pass through blinking gates while chaining clean dodges.
- **Focus Maze**: route through shifting corridors and collect iris tokens.
- **Reflex Rings**: slip through rotating ring gaps as pressure builds.

## Project Goals

- A clean Pygame architecture with separable modes.
- Responsive, good-looking UI without requiring webcam hardware.
- Deterministic logic that can be tested headlessly.
- Small, meaningful commits that show how the project grows.
