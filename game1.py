"""Compatibility launcher for the original project entrypoint."""

from __future__ import annotations

from eye_dodge.app import main


if __name__ == "__main__":
    raise SystemExit(main())
