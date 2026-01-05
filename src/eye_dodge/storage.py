"""Local high score storage."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

from .settings import SAVE_DIR_NAME, SCORES_FILE


@dataclass(frozen=True, slots=True)
class ScoreRecord:
    mode: str
    score: int
    level: int
    combo: int
    seconds: int


class ScoreStore:
    def __init__(self, root: Path | None = None) -> None:
        self.root = root or Path.home() / SAVE_DIR_NAME
        self.path = self.root / SCORES_FILE

    def load(self) -> list[ScoreRecord]:
        if not self.path.exists():
            return []
        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return []
        records = []
        for item in payload if isinstance(payload, list) else []:
            try:
                records.append(ScoreRecord(**item))
            except TypeError:
                continue
        return records

    def best_for(self, mode: str) -> int:
        return max((record.score for record in self.load() if record.mode == mode), default=0)

    def add(self, record: ScoreRecord) -> list[ScoreRecord]:
        records = self.load()
        records.append(record)
        records.sort(key=lambda item: item.score, reverse=True)
        trimmed = records[:50]
        self.root.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps([asdict(item) for item in trimmed], indent=2),
            encoding="utf-8",
        )
        return trimmed
