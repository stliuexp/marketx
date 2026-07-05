import time
import random
from pathlib import Path
import typer
from rich.console import Console
from marketx.config import Config, load_config
from marketx.store import Store
from marketx.schemas import Note, Features
from marketx.normalizer import normalize, dedup
from marketx.extractor.llm_extract import extract_features
from marketx.aggregator import aggregate
from marketx.reporter.charts import render_charts
from marketx.reporter.narrative import generate_narratives
from marketx.reporter.markdown import assemble_report
from marketx.llm_client import LLMClient
from marketx.collector.xhs_adapter import XhsAdapter, AuthError

app = typer.Typer(add_completion=False)
console = Console()


class Orchestrator:
    def __init__(self, cfg: Config, adapter: XhsAdapter | None = None,
                 comments_top: int = 15):
        self.cfg = cfg
        self.adapter = adapter
        self.comments_top = comments_top

    def _collect_raw(self, keyword, limit) -> list[dict]:
        ad = self.adapter or XhsAdapter()
        refs = ad.search(keyword, limit)
        raw_notes = []
        for r in refs:
            if not r.url:
                continue  # 没有 url（含 xsec_token）就无法取详情
            try:
                note = ad.get_note(r.url)
                # 详情里 "comments" 是评论数（字符串）；先保留为 comments_count，再覆盖为评论列表
                note["comments_count"] = note.get("comments")
                note.setdefault("note_id", r.note_id)
                note.setdefault("title", r.title)
                note.setdefault("url", r.url)
                try:
                    note["comments"] = ad.get_comments(r.url, self.comments_top)
                except Exception:
                    note["comments"] = []  # 评论 best-effort：取不到就空
                raw_notes.append(note)
                time.sleep(random.uniform(*self.cfg.collector.request_interval))
            except AuthError:
                raise
            except Exception:
                continue  # 单篇失败跳过，不影响其余
        return raw_notes


def _rel(p: str, base: Path) -> str:
    return Path(p).relative_to(base).as_posix()


def _evidence_pool(notes):
    return [{"n": i + 1, "note_id": n.note_id, "title": n.title, "url": n.url,
             "likes": n.metrics.likes} for i, n in enumerate(notes)]


def _evidence_index(notes):
    return [{"n": i + 1, "title": n.title, "likes": n.metrics.likes, "url": n.url}
            for i, n in enumerate(notes)]


def run_pipeline(keyword: str, limit: int, cache_dir: Path, config: Config,
                 rebuild: str | None = None, since: str | None = None,
                 model: str | None = None, comments_top: int = 15) -> str:
    if model:
        config = config.model_copy(update={"llm": config.llm.model_copy(update={"model": model})})

    if rebuild:
        store = Store.open(cache_dir / "runs" / rebuild)
        notes = store.load_notes()
        features = store.load_features()
    else:
        orch = Orchestrator(config, comments_top=comments_top)
        store = Store.new_run(cache_dir, keyword, "xiaohongshu")
        raw = orch._collect_raw(keyword, limit)
        store.save_raw(raw)
        notes = dedup(normalize(raw, {}, "xiaohongshu"))
        if since:
            notes = [n for n in notes if n.publish_time.strftime("%Y-%m") >= since]
        store.save_notes(notes)
        if not notes:
            raise RuntimeError(
                "未采集到任何笔记。常见原因：bb-browser daemon 超时/不稳定、未登录小红书、或关键词无结果。\n"
                "请先手动验证：bb-browser site xiaohongshu/search \"" + keyword + "\" --json\n"
                "能返回 notes 后重试；也可加 --limit 调整数量。"
            )

        client = LLMClient(config.llm)
        features = [extract_features(n, client, config.taxonomies) for n in notes]
        store.save_features(features)

    stats = aggregate(notes, features, config)
    store.save_stats(stats)

    chart_paths = render_charts(stats, store.charts_dir)
    rel_charts = {k: _rel(p, store.root) for k, p in chart_paths.items()}

    client = LLMClient(config.llm)
    evidence_pool = _evidence_pool(notes)
    narratives = generate_narratives(stats, evidence_pool, client)
    evidence_index = _evidence_index(notes)
    meta = {"keyword": keyword, "sample_size": stats["meta"]["sample_size"],
            "platform": "xiaohongshu", "model": config.llm.model,
            "crawled_at": notes[0].crawl_time.isoformat() if notes else "-"}
    md = assemble_report(stats, narratives, rel_charts, meta, evidence_index)
    return store.save_report(md)


@app.command()
def main(keyword: str,
         limit: int = typer.Option(30),
         platform: str = typer.Option("xiaohongshu"),
         comments_top: int = typer.Option(15),
         concurrency: int = typer.Option(3),
         model: str = typer.Option(None),
         fmt: str = typer.Option("md", "--format"),
         cache_dir: Path = typer.Option(Path.home() / ".marketx"),
         rebuild: str = typer.Option(None),
         since: str = typer.Option(None),
         config_path: Path = typer.Option(Path.home() / ".marketx" / "config.yaml")):
    """生成小红书市场情报报告。"""
    config = load_config(config_path) if Path(config_path).exists() else Config()
    try:
        p = run_pipeline(keyword, limit, cache_dir, config, rebuild, since, model,
                         comments_top)
    except AuthError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(1)
    except RuntimeError as e:
        console.print(f"[red]运行失败：[/red]{e}")
        raise typer.Exit(2)
    console.print(f"[green]报告已生成：[/green]{p}")


@app.command()
def runs(cache_dir: Path = typer.Option(Path.home() / ".marketx")):
    """列出历史 run。"""
    root = cache_dir / "runs"
    if not root.exists():
        console.print("暂无历史 run")
        return
    for d in sorted(root.iterdir()):
        console.print(d.name)


@app.command()
def show(run_id: str, cache_dir: Path = typer.Option(Path.home() / ".marketx")):
    """打开某次报告（打印路径）。"""
    p = cache_dir / "runs" / run_id / "report.md"
    console.print(str(p) if p.exists() else "未找到该 run 的报告")


if __name__ == "__main__":
    app()
