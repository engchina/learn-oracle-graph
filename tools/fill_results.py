#!/usr/bin/env python3
"""原稿の実行結果欄を、実機の検証記録（verification/logs）から書き込む。

原稿には次の印を置きます。

    <!-- result sql-ch06 2 -->
    <!-- /result -->

二つの印の間を、verification/logs/sql-ch06.json の手順 2 を実行したときの結果で
置き換えます。複数の結果ページがある手順では、最後のページを使います。
特定のページを使うときは `<!-- result sql-ch06 2 page=1 -->` と書きます。
列を絞るときは `cols=version,operation` のように列名をカンマで並べます。
手で数字を書き写さないための仕組みです。

    python tools/fill_results.py            # course/ 以下をすべて更新
    python tools/fill_results.py --check    # 更新が必要な原稿があれば終了コード 1
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARK = re.compile(r'(<!-- result (\S+) (\S+)((?: \w+=\S+)*) -->\n)(.*?)(<!-- /result -->)', re.S)


def table(rows):
    head, body = rows[0], rows[1:]
    def cell(v):
        v = v.replace('<', '&lt;').replace('>', '&gt;')
        return v.replace('|', '\\|').replace('\n', ' ') or ' '
    out = ['| ' + ' | '.join(cell(h) for h in head) + ' |',
           '|' + '|'.join('---' for _ in head) + '|']
    out += ['| ' + ' | '.join(cell(v) for v in r) + ' |' for r in body]
    return '\n'.join(out)


def render(page):
    if page.get('error'):
        lines = []
        for line in page['error'].strip().split('\n')[:4]:
            if line.startswith('== '):  # 以降は SQL の該当箇所の図示なので省く
                break
            lines.append(line)
        return '```text\n' + '\n'.join(lines) + '\n```'
    if page.get('rows'):
        return table(page['rows'])
    return '```text\n' + (page.get('text') or '').strip() + '\n```'


def pick(page, cols):
    # 列の多い結果（DESCRIBE HISTORY など）から、本文で説明する列だけを残す
    if not page.get('rows'):
        return page
    head = page['rows'][0]
    idx = [head.index(c) for c in cols.split(',')]
    return dict(page, rows=[[r[i] for i in idx] for r in page['rows']])


def block(log, step, opts):
    data = json.loads((ROOT / 'verification/logs' / f'{log}.json').read_text(encoding='utf-8'))
    pages = data['steps'][step]['pages']
    if 'cols' in opts:
        pages = [pick(p, opts['cols']) for p in pages]
    if 'page' in opts:
        return render(pages[int(opts['page']) - 1])
    if opts.get('all') == '1':
        return '\n\n'.join(render(p) for p in pages)
    return render(pages[-1])


def fill(text):
    def rep(m):
        opts = dict(o.split('=') for o in m.group(4).split())
        return m.group(1) + block(m.group(2), m.group(3), opts) + '\n' + m.group(6)
    return MARK.sub(rep, text)


def main():
    check = '--check' in sys.argv
    stale = []
    for p in sorted((ROOT / 'course').rglob('*.md')):
        old = p.read_text(encoding='utf-8')
        new = fill(old)
        if new != old:
            stale.append(p)
            if not check:
                p.write_text(new, encoding='utf-8')
    for p in stale:
        print(('要更新: ' if check else '更新: ') + str(p.relative_to(ROOT)))
    sys.exit(1 if check and stale else 0)


if __name__ == '__main__':
    main()
