from dataclasses import dataclass, field


@dataclass
class PlayerState:
    persona: str
    processed_clues: list[str] = field(default_factory=list)
    solved_clues: list[str] = field(default_factory=list)
    consecutive_misses: int = 0
    gave_up: bool = False
    attempts: list[dict] = field(default_factory=list)
