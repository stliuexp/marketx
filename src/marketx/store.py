import json
import re
from datetime import datetime
from pathlib import Path
from marketx.schemas import Note, Features

def _slug(s: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]+", "_", s)[:20] or "run"

class Store:
    def __init__(self, root: Path, run_id: str):
        self.root = Path(root)
        self.run_id = run_id
        self.charts_dir = self.root / "charts"
        self.charts_dir.mkdir(parents=True, exist_ok=True)

    @classmethod
    def new_run(cls, cache_dir: Path | str, keyword: str, platform: str) -> "Store":
        ts = datetime.now().strftime("%Y%m%d-%H%M%S")
        run_id = f"{ts}-{platform}-{_slug(keyword)}"
        root = Path(cache_dir) / "runs" / run_id
        root.mkdir(parents=True, exist_ok=True)
        return cls(root, run_id)

    @classmethod
    def open(cls, run_root: Path | str) -> "Store":
        root = Path(run_root)
        return cls(root, root.name)

    def _path(self, name: str) -> Path:
        return self.root / name

    def _save_json(self, name: str, obj):
        self._path(name).write_text(
            json.dumps(obj, ensure_ascii=False, indent=2, default=str),
            encoding="utf-8",
        )

    def _load_json(self, name: str):
        return json.loads(self._path(name).read_text(encoding="utf-8"))

    def save_raw(self, raw: list): self._save_json("raw.json", raw)
    def save_notes(self, notes: list[Note]):
        self._save_json("notes.json", [n.model_dump(mode="json") for n in notes])
    def load_notes(self) -> list[Note]:
        return [Note.model_validate(x) for x in self._load_json("notes.json")]

    def save_features(self, feats: list[Features]):
        self._save_json("features.json", [f.model_dump(mode="json") for f in feats])
    def load_features(self) -> list[Features]:
        return [Features.model_validate(x) for x in self._load_json("features.json")]

    def save_stats(self, stats: dict): self._save_json("stats.json", stats)
    def load_stats(self) -> dict: return self._load_json("stats.json")

    def save_report(self, markdown: str) -> str:
        p = self._path("report.md")
        p.write_text(markdown, encoding="utf-8")
        return str(p)
