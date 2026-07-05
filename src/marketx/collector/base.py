from typing import Protocol, runtime_checkable
from dataclasses import dataclass

@dataclass
class NoteRef:
    note_id: str
    title: str

@runtime_checkable
class PlatformAdapter(Protocol):
    @property
    def platform(self) -> str: ...
    def search(self, keyword: str, limit: int) -> list[NoteRef]: ...
    def get_note(self, note_id: str) -> dict: ...
    def get_comments(self, note_id: str, top_k: int) -> list[dict]: ...
