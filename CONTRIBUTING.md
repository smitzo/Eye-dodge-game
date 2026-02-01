# Contributing

Thanks for improving Eye Dodge Arcade.

## Local Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Use this for optional webcam controls:

```bash
pip install -e ".[dev,sensors]"
```

## Checks

```bash
scripts/check.sh
```

## Commit Style

Prefer small commits that each explain one gameplay, UI, test, or documentation change.
