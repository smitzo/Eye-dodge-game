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

Enable sensors at launch:

```bash
python -m eye_dodge --sensors
```

## Controls

- Move: `WASD`, arrow keys, or mouse
- Dash: `Space`
- Select / confirm: `Enter` or click
- Pause: `P`
- Back: `Esc`
- Sensor toggle: `H`
- Leaderboard: `L`

When sensors are enabled, eye gaze and index-finger position can steer the player. Pinch to dash and show an open palm to confirm menu actions.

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

## Project Structure

```text
src/eye_dodge/
  app.py              # Pygame window, menu, state flow
  sensors.py          # Optional eye, hand, and finger tracking
  modes/              # Five playable subgames
  models.py           # Core gameplay dataclasses
  storage.py          # Local high-score persistence
  ui.py               # Shared rendering helpers
tests/                # Headless logic and mode tests
docs/                 # Architecture and sensor notes
```

## Quality Checks

```bash
scripts/check.sh
```

The check script compiles the source tree and runs the pytest suite.
