from dataclasses import dataclass
import math
from typing import Union

Number = Union[int, float]

MAX_SESSIONS = 1_000_000
MAX_TIME = 1_000_000_000


def _check_number(value: object, field_name: str, session_id: object) -> None:
    # Reject bool explicitly because bool is a subclass of int in Python.
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(
            f"Session {session_id}: {field_name} must be a number, "
            f"got {type(value).__name__}"
        )
    if not math.isfinite(value):
        raise ValueError(
            f"Session {session_id}: {field_name} ({value}) must be finite"
        )


@dataclass(frozen=True)
class Session:
    """Represents one scheduled lab session on the half-open interval [start, finish)."""

    id: int
    start: Number
    finish: Number

    def __post_init__(self) -> None:
        if isinstance(self.id, bool) or not isinstance(self.id, int):
            raise ValueError(
                f"Session {self.id}: id must be an int, got {type(self.id).__name__}"
            )
        _check_number(self.start, "start", self.id)
        _check_number(self.finish, "finish", self.id)
        if self.start < 0:
            raise ValueError(
                f"Session {self.id}: start ({self.start}) must be >= 0"
            )
        if self.finish > MAX_TIME:
            raise ValueError(
                f"Session {self.id}: finish ({self.finish}) must be <= {MAX_TIME}"
            )
        if self.start >= self.finish:
            raise ValueError(
                f"Session {self.id}: start ({self.start}) must be less than "
                f"finish ({self.finish})"
            )
