"""原稿のリンクと図を検査する（GitHub Actions でも動かす）。

    python3 tools/check.py

- README.md・design/・course/ の相対リンクと画像のパスが実在するか
- images/ の図のファイル名が images/chNN/NN_名前.png（.svg）の規則に合っているか
- 原稿に、IP アドレスや OCID のような書いてはいけない値がないか
外部のリンク（https://）は lychee で別に検査する。archive/v1/ は前版なので対象にしない。
"""
import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)\)")
FIGURE = re.compile(r"(ch\d{2}|appendix)/\d{2}_[a-z0-9-]+\.(png|svg)$|appendix/[A-E]-\d{2}_[a-z0-9-]+\.(png|svg)$")
SECRET = [(re.compile(r"ocid1\.[a-z0-9]+\.oc1\.[a-z0-9-]*\.[a-z0-9]{20,}"), "OCID"),
          (re.compile(r"(?<![\d.])(?!(?:127|10|0)\.)(\d{1,3}\.){3}\d{1,3}(?![\d.])"), "IP アドレス")]
ALLOWED_IP = {"0.0.0.0", "127.0.0.1"}


def documents():
    yield ROOT / "README.md"
    yield from sorted((ROOT / "design").glob("*.md"))
    yield from sorted((ROOT / "course").rglob("*.md"))


def main():
    problems = []
    for doc in documents():
        text = doc.read_text(encoding="utf-8")
        rel = doc.relative_to(ROOT)
        prose = re.sub(r"```.*?```", "", text, flags=re.S)  # コードブロックの中の例は検査しない
        for target in LINK.findall(prose):
            if re.match(r"[a-z]+:", target) or target.startswith("#"):
                continue
            path = (doc.parent / unquote(target.split("#")[0])).resolve()
            if not path.exists():
                problems.append(f"{rel}: リンク先がありません: {target}")
        for pattern, kind in SECRET:
            for m in pattern.finditer(text):
                value = m.group(0)
                if kind == "IP アドレス" and (value in ALLOWED_IP or any(int(x) > 255 for x in value.split("."))):
                    continue
                problems.append(f"{rel}: {kind}のような値があります: {value}")
    for image in sorted((ROOT / "images").rglob("*")) if (ROOT / "images").exists() else []:
        if image.is_file() and not FIGURE.search(image.relative_to(ROOT / "images").as_posix()):
            problems.append(f"図のファイル名が規則に合いません: {image.relative_to(ROOT)}")
    print("\n".join(problems) or "問題はありません")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
