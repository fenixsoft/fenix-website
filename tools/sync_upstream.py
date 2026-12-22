#!/usr/bin/env python3
"""sync_upstream.py — 把 Fenix Harness 上游内容（docs/help + agents）同步进 website 仓库副本。

设计目标（与 inject_agents 同构的「构建期单一数据源」）：
  - 仓库内保留一份副本（upstream/），离线/上游不可达时构建仍可进行；
  - 构建时自动联网更新副本（build_site.py 调用 ensure_upstream()），
    更新成功则用最新内容，失败则回退到副本并明确告警；
  - 副本变更进入 git diff，可审查上游到底改了什么；
  - 不复制整仓库，只取网站真正消费的两个子树，控制仓库体积。

目录布局（docs/help 整棵子树照搬上游，含英文覆写层与语义图）：
  upstream/
    docs/help/**/*.md          中文文档（getting-started/guides/reference/runbooks/scenarios + 顶层）
    docs/help/en/**/*.md       英文覆写层（与中文同相对路径）
    docs/help/diagrams/**/*.svg  语义 SVG 图（diagrams/ 中文、diagrams/en/ 英文）
    docs/help/images/*         随文截图
    docs/help/manifest.json    目录清单真相源（顺序/分组/双语标题，Fenix Harness --check 守护）
    docs/help/*.txt            随文索引（llms.txt 等）
    agents/*.md
    .source.json    {"repo","commit","synced_at","help_pages","help_pages_en","agents"}

用法：
  python3 tools/sync_upstream.py            # 同步（联网）
  python3 tools/sync_upstream.py --check    # 仅校验副本完整性
  python3 tools/sync_upstream.py --offline  # 强制使用副本，不联网
"""
from __future__ import annotations
import io, json, os, shutil, subprocess, sys, tarfile, tempfile, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UPSTREAM = ROOT / "upstream"
SRC_REPO_URL = os.environ.get("FENIX_HARNESS_SRC_URL", "https://github.com/fenixsoft/fenix-harness")
SRC_ARCHIVE_URL = os.environ.get(
    "FENIX_HARNESS_SRC_ARCHIVE", "https://codeload.github.com/fenixsoft/fenix-harness/tar.gz/refs/heads/main")
GIT_ATTEMPTS = int(os.environ.get("FENIX_HARNESS_GIT_ATTEMPTS", "3"))
ARCHIVE_ATTEMPTS = int(os.environ.get("FENIX_HARNESS_ARCHIVE_ATTEMPTS", "2"))
STAGE = ROOT / ".site-cache" / "fenix-harness-stage"

# 网站真正消费的上游子树（相对上游仓库根）
SUBTREES = {
    "docs/help": "docs/help",
    "agents": "agents",
}


class SyncError(Exception):
    pass


# ---------------------------------------------------------------- copy helpers
def _copy_tree(src: Path, dst: Path, keep_exts: tuple[str, ...] | None = None) -> int:
    """复制目录，仅保留指定扩展名（None = 全部）。返回文件数。"""
    n = 0
    for p in sorted(src.rglob("*")):
        if not p.is_file():
            continue
        if keep_exts and p.suffix.lower() not in keep_exts:
            continue
        rel = p.relative_to(src)
        (dst / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, dst / rel)
        n += 1
    return n


def _write_source(commit: str | None, help_pages: int, help_pages_en: int, agents: int,
                  channel: str) -> None:
    UPSTREAM.mkdir(parents=True, exist_ok=True)
    meta = {
        "repo": SRC_REPO_URL,
        "commit": commit,
        "synced_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "help_pages": help_pages,
        "help_pages_en": help_pages_en,
        "agents": agents,
        "channel": channel,
    }
    (UPSTREAM / ".source.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- fetch channels
def _fetch_git() -> tuple[Path, str]:
    """git 通道：浅克隆到暂存目录，返回 (仓库根, commit)。"""
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(
        ["git", "clone", "--depth", "1", SRC_REPO_URL, str(STAGE)],
        capture_output=True, text=True)
    if proc.returncode != 0:
        tail = (proc.stderr or proc.stdout or "").strip().splitlines()
        raise SyncError("git clone 失败: " + (tail[-1][:200] if tail else f"exit={proc.returncode}"))
    commit = subprocess.run(["git", "-C", str(STAGE), "rev-parse", "HEAD"],
                            capture_output=True, text=True).stdout.strip() or ""
    return STAGE, commit


def _fetch_archive() -> tuple[Path, str]:
    """tarball 通道：下载归档到暂存目录并解包，返回 (仓库根, commit?)。

    归档不含 commit sha，返回空串由调用方按 "archive" 记录。
    """
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(SRC_ARCHIVE_URL, headers={
        "User-Agent": "fenix-website-sync", "Accept": "application/gzip"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        blob = resp.read()
    if len(blob) < 1024:
        raise SyncError(f"归档响应异常小（{len(blob)} 字节）")
    with tempfile.TemporaryDirectory(dir=str(STAGE.parent)) as td:
        with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as tf:
            members = tf.getmembers()
            top = members[0].name.split("/")[0]
            tf.extractall(td, members=members, filter="data")  # type: ignore[call-arg]
        shutil.move(str(Path(td) / top), str(STAGE))
    return STAGE, ""


def _fetch() -> tuple[Path, str, str]:
    """双通道拉取：git 优先，连续失败降级 tarball。返回 (根, commit, 通道名)。"""
    last = ""
    for attempt in range(1, GIT_ATTEMPTS + 1):
        try:
            root, commit = _fetch_git()
            return root, commit, "git"
        except Exception as exc:
            last = str(exc)
            print(f"[sync] git 通道 {attempt}/{GIT_ATTEMPTS} 失败：{last}", file=sys.stderr)
            time.sleep(min(2 ** attempt, 8))
    print("[sync] git 通道不可用，降级 tarball", file=sys.stderr)
    for attempt in range(1, ARCHIVE_ATTEMPTS + 1):
        try:
            root, commit = _fetch_archive()
            return root, commit, "archive"
        except Exception as exc:
            last = str(exc)
            print(f"[sync] tarball 通道 {attempt}/{ARCHIVE_ATTEMPTS} 失败：{last}", file=sys.stderr)
            time.sleep(min(2 ** attempt, 8))
    raise SyncError(f"上游拉取失败（git ×{GIT_ATTEMPTS} + tarball ×{ARCHIVE_ATTEMPTS}）：{last}")


# ---------------------------------------------------------------- public API
def refresh() -> dict:
    """联网刷新 upstream/ 副本。返回新写入的 .source.json 内容。"""
    root, commit, channel = _fetch()
    try:
        help_root = root / "docs" / "help"
        if not help_root.is_dir():
            raise SyncError("上游缺少 docs/help/，疑似结构变更")
        if not (help_root / "manifest.json").is_file():
            raise SyncError("上游 docs/help/ 缺少 manifest.json，疑似结构变更"
                            "（网站目录清单以其为真相源）")
        if not (root / "agents").is_dir():
            raise SyncError("上游缺少 agents/，疑似结构变更")
        # 先写到临时目录再整体替换，避免半成品
        tmp = UPSTREAM.parent / (UPSTREAM.name + ".tmp")
        if tmp.exists():
            shutil.rmtree(tmp)
        tmp.mkdir(parents=True)
        # 整棵子树照搬：中文/英文 md、diagrams/*.svg、images/*、manifest.json、*.txt
        n_help = _copy_tree(help_root, tmp / "docs" / "help")
        n_agents = _copy_tree(root / "agents", tmp / "agents", keep_exts=(".md",))
        n_zh, n_en = count_zh_en(tmp / "docs" / "help")
        if n_help < 5 or n_zh < 5:
            raise SyncError(f"docs/help 仅复制到 {n_help} 个文件（中文 {n_zh} 篇），疑似结构变更")
        if n_agents < 5:
            raise SyncError(f"agents/ 仅复制到 {n_agents} 个文件，疑似结构变更")
        if UPSTREAM.exists():
            shutil.rmtree(UPSTREAM)
        shutil.move(str(tmp), str(UPSTREAM))
    finally:
        if STAGE.exists():
            shutil.rmtree(STAGE, ignore_errors=True)
    _write_source(commit, n_zh, n_en, n_agents, channel)
    meta = json.loads((UPSTREAM / ".source.json").read_text(encoding="utf-8"))
    print(f"[sync] 已同步到 upstream/：docs/help {n_help} 文件（中文 {n_zh} 篇 / 英文 {n_en} 篇）、"
          f"agents {n_agents} 文件（通道 {channel}，commit {(commit or 'n/a')[:12]}）")
    return meta


def count_zh_en(help_dir: Path) -> tuple[int, int]:
    """统计 docs/help 下的中文 / 英文 md 篇数（顶层 en/ 子树即英文覆写层）。"""
    zh = [p for p in help_dir.rglob("*.md") if p.relative_to(help_dir).parts[0] != "en"]
    en = list((help_dir / "en").rglob("*.md")) if (help_dir / "en").is_dir() else []
    return len(zh), len(en)


def verify_snapshot(require_manifest: bool = True) -> dict:
    """校验仓库副本可用；返回 .source.json（缺失则给最小元数据）。

    副本必须携带整棵 docs/help 子树：manifest.json（目录清单真相源）、中文 md
    （按 zh 集计数）、英文覆写层 en/、语义图 diagrams/、截图 images/。
    manifest.json 的口径分两档：--check 完整性门（require_manifest=True，默认）
    缺失即失败并指名缺件——上游结构回归须在渲染前拦截；构建期门
    （require_manifest=False，ensure() 走这档）缺失只打印 WARN——目录清单由
    build_site 的 load_help_catalog 回退到文件树推断，老结构上游仍可构建，
    不让整个构建因缺 manifest 而失败。
    """
    help_dir = UPSTREAM / "docs" / "help"
    agents_dir = UPSTREAM / "agents"
    if not help_dir.is_dir():
        raise SyncError(f"upstream/docs/help 不存在（{help_dir}）")
    manifest = help_dir / "manifest.json"
    if not manifest.is_file():
        if require_manifest:
            raise SyncError(f"upstream/docs/help 缺少 manifest.json（{manifest}）——"
                            "目录清单真相源缺失，副本疑似损坏或上游结构变更")
        print("[sync] WARN upstream/docs/help 缺少 manifest.json——构建期容忍，"
              "目录清单回退到文件树推断", file=sys.stderr)
    for sub in ("en", "diagrams", "images"):
        if not (help_dir / sub).is_dir():
            print(f"[sync] WARN upstream/docs/help 缺少 {sub}/（旧结构副本？）", file=sys.stderr)
    agents = list(agents_dir.glob("*.md"))
    n_zh, n_en = count_zh_en(help_dir)
    if n_zh < 5:
        raise SyncError(f"upstream/docs/help 仅 {n_zh} 篇中文 markdown，副本疑似损坏")
    if len(agents) < 5:
        raise SyncError(f"upstream/agents 仅 {len(agents)} 篇 markdown，副本疑似损坏")
    meta_path = UPSTREAM / ".source.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.is_file() else {}
    meta.setdefault("help_pages", n_zh)
    meta.setdefault("help_pages_en", n_en)
    meta.setdefault("agents", len(agents))
    return meta


def ensure(force_offline: bool = False) -> tuple[Path, dict, bool]:
    """构建期入口：尝试刷新副本，失败则回退。

    返回 (上游根路径, 元数据, 是否刚刷新)。
    构建只读 UPSTREAM，不再直接触碰网络克隆目录。
    """
    if force_offline:
        meta = verify_snapshot(require_manifest=False)
        return UPSTREAM, meta, False
    try:
        meta = refresh()
        return UPSTREAM, meta, True
    except Exception as exc:
        print(f"[build_site]   WARN 上游同步失败，回退到仓库副本：{exc}", file=sys.stderr)
        meta = verify_snapshot(require_manifest=False)
        stale = meta.get("synced_at", "unknown")
        print(f"[build_site]   使用 upstream/ 副本（同步于 {stale}）", file=sys.stderr)
        return UPSTREAM, meta, False


if __name__ == "__main__":
    try:
        if "--check" in sys.argv:
            m = verify_snapshot()
            print("upstream/ 副本可用：", json.dumps(m, ensure_ascii=False))
            sys.exit(0)
        if "--offline" in sys.argv:
            m = verify_snapshot()
            print("upstream/ 副本可用（未联网）：", json.dumps(m, ensure_ascii=False))
        else:
            refresh()
    except SyncError as e:
        print(f"[sync] 失败：{e}", file=sys.stderr)
        sys.exit(1)
