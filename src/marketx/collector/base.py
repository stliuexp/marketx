from typing import Protocol, runtime_checkable
from dataclasses import dataclass, field

@dataclass
class NoteRef:
    note_id: str
    title: str
    url: str = ""

@runtime_checkable
class PlatformAdapter(Protocol):
    @property
    def platform(self) -> str: ...
    def search(self, keyword: str, limit: int) -> list[NoteRef]: ...
    def get_note(self, ref: str) -> dict: ...
    def get_comments(self, ref: str, top_k: int) -> list[dict]: ...
