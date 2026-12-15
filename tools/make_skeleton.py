"""design/01-章立て.md から、まだ書いていない章の骨子（course/NN-部名/chNN.md）を作る。

    python3 tools/make_skeleton.py

すでにある章のファイルは書き換えない。本文を書き始めた章は、骨子の印（SKELETON）を外す。
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "design" / "01-章立て.md"
# 部の番号と、course/ の下のディレクトリ名。tools/publish.py の PARTS と同じ並び
PART_DIRS = ["01-setup", "02-sql-pgq", "03-graph-studio", "04-algorithms", "05-rdf", "06-genai"]
MARK = "<!-- SKELETON: design/01-章立て.md から生成。本文を書いたらこの行を消す -->"
KIND = {"G": "Graph Studio の画面", "A": "Database Actions の画面", "O": "OCI コンソール", "D": "自作の図",
        "T": "端末・SQL の出力"}


def chapters():
    """章立てを (部の番号, 章番号, 章題, 導入文, Step の行, 補足) の並びで返す。"""
    text = PLAN.read_text(encoding="utf-8").split("\n## 付録")[0]
    part = 0
    for block in re.split(r"\n(?=## |### )", text):
        head = block.splitlines()[0]
        if re.match(r"## 第\d+部", head):
            part = int(re.search(r"第(\d+)部", head).group(1))
            continue
        m = re.match(r"### 第(\d+)章　(.+)", head)
        if not m:
            continue
        lines = block.splitlines()[1:]
        lead = [l for l in lines if l and not l.startswith("|") and not l.startswith("**")]
        rows = [[c.strip() for c in l.strip("|").split("|")] for l in lines
                if re.match(r"\|\s*\d+\s*\|", l)]
        notes = [l for l in lines if l.startswith("**実機で先に確認すること**")]
        yield part, int(m.group(1)), m.group(2), lead, rows, notes


def nav(n, total, files):
    prev = f"[← 第{n-1}章](../{files[n-2]})" if n > 1 else "[← はじめに](../../README.md)"
    nxt = f"[第{n+1}章 →](../{files[n]})" if n < total else "[目次 →](../../README.md)"
    return f"{prev} ｜ [目次](../../README.md) ｜ {nxt}"


def body(n, title, lead, rows, notes):
    out = [f"# 第{n}章　{title}", "", "{nav}", "", MARK, "",
           "> **執筆前の骨子です。** 手順と図は、新しく作った標準環境で確かめてから書きます。",
           ""]
    out += lead + [""] if lead else []
    out += ["## この章で行うこと", "", "| Step | 内容 | 図の種類 |", "|---|---|---|"]
    out += [f"| {r[0]} | {r[1]} | {KIND.get(r[4], r[4])} |" for r in rows]
    out.append("")
    figure = 0
    for r in rows:
        out += [f"## Step {r[0]}　{r[1]}", ""]
        names = [x.strip() for x in r[2].split("、") if x.strip() not in ("", "-")]
        if names:
            for name in names:
                figure += 1
                out.append(f"- 図 {n}-{figure}（{KIND.get(r[4], r[4])}、`{name}`）：{r[3]}")
        else:
            out.append(f"- 本文に載せるもの（{KIND.get(r[4], r[4])}）：{r[3]}")
        out.append("")
    if notes:
        out += ["## 実機で先に確かめること", ""]
        out += [re.sub(r"^\*\*実機で先に確認すること\*\*：", "", x) for x in notes]
        out.append("")
    out += ["## まとめ", "", "（本文を書いたあとに、この章で作ったものと次の章で使うものを書く）", ""]
    return "\n".join(out)


def main():
    items = list(chapters())
    files = [f"{PART_DIRS[p-1]}/ch{n:02}.md" for p, n, *_ in items]
    made = 0
    for (part, n, title, lead, rows, notes), rel in zip(items, files):
        path = ROOT / "course" / rel
        if path.exists():
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        text = body(n, title, lead, rows, notes).replace("{nav}", nav(n, len(items), files))
        path.write_text(text, encoding="utf-8")
        made += 1
    print(f"{made} 章の骨子を作りました（全 {len(items)} 章）")


if __name__ == "__main__":
    main()
