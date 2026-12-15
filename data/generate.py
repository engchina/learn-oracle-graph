"""こもれび銀行の演習データを作る（標準ライブラリだけ、乱数の種は固定）。

    python data/generate.py

data/official/ の公式 bank graph（UPL）を読み、表名・列名・行数・送金の辺はそのままに、
名義をカナに、金額を円（100倍）に、摘要を日本語にする。補うデータ（顧客・口座の所有・国・端末・
ログイン・調査案件・調査メモ）を作り、埋め込んだ正解を data/answers.json に書く。
何度実行しても同じファイルができる。
"""
import csv
import json
import random
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

DATA = Path(__file__).resolve().parent
OFFICIAL = DATA / "official"
SEED = 20261215
YEN = 100  # 公式の金額 → 円（著者の決定）
BIG = 2_000_000  # 高額の輪の送金はこれ以上、公式の送金はすべてこれ未満
RING_START = {3: 3_000_000, 4: 4_000_000, 5: 5_000_000}
RING_STEP = 40_000  # 輪を一つ進むごとに減らす額
T0 = datetime(2026, 10, 1)

SURNAMES = ("アオキ イシイ イノウエ ウエダ エンドウ オオタ オガワ カトウ キムラ クボタ コバヤシ サイトウ サカモト "
            "ササキ シミズ スズキ タカハシ タナカ タムラ ナカムラ ニシムラ ノムラ ハセガワ ハヤシ ヒラノ フクダ "
            "フジタ マツモト ミウラ ミヤザキ モリタ ヤマグチ ヤマダ ヤマモト ヨシダ ワタナベ").split()
GIVEN = ("アイ アキラ アヤ イツキ エミ カオル ケンタ コウジ サキ サトシ ショウタ ダイキ タクミ チカ ツバサ トモコ "
         "ナオキ ナナミ ハルカ ヒロシ ヒナ マコト マサミ ミサキ ミツル ユイ ユウキ ユミ リョウ レイ").split()
CORP_A = "ミナト アオバ ハルカゼ ソラマチ キタハマ ツバサ ヒカリ モリノ サクラギ ナギサ".split()
CORP_B = "ショウジ ブツリュウ トレーディング サービス コウギョウ システム".split()
COUNTRIES = [("JP", "日本", "STANDARD"), ("US", "アメリカ合衆国", "STANDARD"), ("GB", "イギリス", "STANDARD"),
             ("SG", "シンガポール", "STANDARD"), ("KR", "韓国", "STANDARD"), ("VN", "ベトナム", "STANDARD"),
             ("PH", "フィリピン", "STANDARD"), ("XY", "架空の高リスク国", "ELEVATED"),
             ("XZ", "架空の制裁対象国", "SANCTIONED")]
FOREIGN = ["US", "GB", "SG", "KR", "VN", "PH"]
NORMAL = ["家賃", "給与", "仕送り", "立替金の精算", "会費", "売掛金の入金", "業務委託料", "借入金の返済", "割り勘の精算",
          "学費", "光熱費の精算", "贈答品の代金", "中古品の代金", "旅行代金", "保険料"]
GIFT = ["ギフトカード代金", "電子ギフトの購入代金", "プリペイドカードの買取", "ギフト券の買取代金",
        "電子マネーのチャージ代行", "ポイントカードの購入代金"]  # お金が集まる口座への入金だけに使う


def read(name):
    with open(OFFICIAL / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write(name, header, rows):
    with open(DATA / name, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def ts(t):
    return t.strftime("%Y-%m-%d %H:%M:%S")


def cycles(edges, longest):
    """出発点を最小の口座番号にした単純な輪を、口座の並び（タプル）で返す。"""
    out = defaultdict(set)
    for s, d in edges:
        out[s].add(d)
    found = []

    def walk(start, node, path):
        for n in sorted(out[node]):
            if n == start and len(path) >= 2:
                found.append(tuple(path))
            elif n > start and n not in path and len(path) < longest:
                walk(start, n, path + [n])

    for s in sorted(out):
        walk(s, s, [s])
    return found


def pagerank(nodes, edges, damping=0.85, rounds=100):
    out = defaultdict(list)
    for s, d in edges:
        out[s].append(d)
    rank = {n: 1 / len(nodes) for n in nodes}
    for _ in range(rounds):
        dangling = sum(rank[n] for n in nodes if not out[n])
        nxt = {n: (1 - damping) / len(nodes) + damping * dangling / len(nodes) for n in nodes}
        for s in nodes:
            for d in out[s]:
                nxt[d] += damping * rank[s] / len(out[s])
        rank = nxt
    return rank


def main():
    rng = random.Random(SEED)
    accounts = read("BANK_ACCOUNTS.csv")
    transfers = read("BANK_TRANSFERS.csv")
    ids = [int(a["ID"]) for a in accounts]
    edges = [(int(t["SRC_ACCT_ID"]), int(t["DST_ACCT_ID"])) for t in transfers]
    pair = Counter(edges)
    indeg = Counter(d for _, d in edges)
    inn = defaultdict(list)
    outn = defaultdict(list)
    for s, d in edges:
        inn[d].append(s)
        outn[s].append(d)

    # お金が集まる口座：公式のデータで入金の件数が最も多い2口座
    top = indeg.most_common()
    mules = sorted(a for a, n in top if n == top[0][1])
    assert len(mules) == 2, top[:3]
    special = set(mules)

    # 高額の輪：公式にある 3・4・5 口座の輪から一つずつ。互いに口座を共有せず、各区間の送金は1件だけ
    natural = cycles(edges, 5)
    rings = {}
    for k in (3, 4, 5):
        cands = [c for c in natural if len(c) == k and not special & set(c)
                 and all(pair[(c[i], c[(i + 1) % k])] == 1 and pair[(c[(i + 1) % k], c[i])] == 0 for i in range(k))]
        ring = rng.choice(cands)
        rings[k] = list(ring)
        special |= set(ring)

    # 共用端末のまとまり：G1 はある口座と送金先3口座、G2 はお金が集まる口座 mules[0] への送金元3口座
    def free(a):
        return a not in special and a not in mules

    heads = [a for a in ids if free(a) and len({d for d in outn[a] if free(d) and d != a}) >= 3]
    head = rng.choice(heads)
    g1 = [head] + rng.sample(sorted({d for d in outn[head] if free(d) and d != head}), 3)
    special |= set(g1)
    g2 = rng.sample(sorted({s for s in inn[mules[0]] if free(s)}), 3)
    special |= set(g2)

    # 顧客：900人。特別な口座は1口座だけの顧客が持つ。100人は2口座を持つ
    others = [a for a in ids if a not in special]
    rng.shuffle(others)
    groups = [[a] for a in sorted(special)] + [others[i:i + 2] for i in range(0, 200, 2)] + [[a] for a in others[200:]]
    assert len(groups) == 900 and sum(map(len, groups)) == 1000
    pair_groups = [g for g in groups if len(g) == 2]
    rng.shuffle(groups)
    owner = {}
    customers = []
    names = rng.sample([f"{s} {g}" for s in SURNAMES for g in GIVEN], 900)
    corps = [f"カ）{a}{b}" for a in CORP_A for b in CORP_B]
    rng.shuffle(corps)
    plain = [i for i, g in enumerate(groups) if not special & set(g)]
    business = set(rng.sample(plain, 60))
    for i, g in enumerate(groups):
        cid = f"C{i + 1:04}"
        kind = "BUSINESS" if i in business else "PERSON"
        name = corps.pop() if kind == "BUSINESS" else names[i]
        country = "JP" if rng.random() < 0.9 else rng.choice(FOREIGN)
        customers.append([cid, name, kind, country, 0])
        for a in g:
            owner[a] = cid
    by_id = {c[0]: c for c in customers}

    def set_country(cid, code):
        by_id[cid][3] = code

    # 国：XZ（制裁対象）に6人、XY（高リスク）に10人
    # mules[0] への送金元は除く（調査メモの問いの答えを一人にする）
    senders = {owner[s] for s in inn[mules[0]]}
    single_plain = [owner[g[0]] for i, g in enumerate(groups) if i in plain and len(g) == 1
                    and by_id[owner[g[0]]][2] == "PERSON" and owner[g[0]] not in senders]
    rng.shuffle(single_plain)
    two = rng.choice(pair_groups)
    sanctioned = [owner[mules[1]], owner[two[0]]] + single_plain[:4]
    gift_sender = owner[g2[0]]  # 調査メモの問いの答え（mules[0] に送金し、XY に住む）
    elevated = [gift_sender] + single_plain[4:13]
    for cid in sanctioned:
        set_country(cid, "XZ")
    for cid in elevated:
        set_country(cid, "XY")
    for c in customers:
        bonus = {"XY": 30, "XZ": 50}.get(c[3], 0)
        c[4] = min(99, rng.randint(5, 40) + bonus)

    # BANK_ACCOUNTS：名義は所有者の名前、残高は円
    acct_rows = [[a["ID"], by_id[owner[int(a["ID"])]][1], int(float(a["BALANCE"]) * YEN)] for a in accounts]

    # BANK_TRANSFERS：辺はそのまま。金額は円、高額の輪だけ金額を書き換える
    ring_amount = {}
    for k, ring in rings.items():
        for i in range(k):
            ring_amount[(ring[i], ring[(i + 1) % k])] = RING_START[k] - RING_STEP * i
    txn_rows = []
    for t in transfers:
        s, d = int(t["SRC_ACCT_ID"]), int(t["DST_ACCT_ID"])
        amount = ring_amount.get((s, d), int(t["AMOUNT"]) * YEN)
        assert (amount >= BIG) == ((s, d) in ring_amount)
        desc = rng.choice(GIFT) if d in mules else "業務委託料" if (s, d) in ring_amount else rng.choice(NORMAL)
        txn_rows.append([t["TXN_ID"], s, d, desc, amount])

    # 端末とログイン：顧客ごとに自分の端末を1台（法人は2台）。2口座の顧客は同じ端末を使う（正常）
    devices = []
    own_devices = {}
    for c in customers:
        own_devices[c[0]] = [len(devices) + j for j in range(2 if c[2] == "BUSINESS" else 1)]
        devices += [None] * len(own_devices[c[0]])
    shared = {"G1": len(devices), "G2": len(devices) + 1}
    devices += [None, None]
    order = list(range(len(devices)))
    rng.shuffle(order)
    dev_id = {n: f"D{order[n] + 1:04}" for n in range(len(devices))}
    device_rows = []
    for n in range(len(devices)):
        fp = "fp-" + "".join(rng.choice("0123456789abcdef") for _ in range(8))
        device_rows.append([dev_id[n], fp, ts(T0 - timedelta(days=rng.randint(30, 400), seconds=rng.randint(0, 86399)))])
    device_rows.sort()
    logins = []
    for a in ids:
        mine = own_devices[owner[a]]
        for _ in range(rng.randint(3, 8)):
            logins.append((T0 + timedelta(seconds=rng.randint(0, 61 * 86400 - 1)), a, dev_id[rng.choice(mine)]))
    for key, members in (("G1", g1), ("G2", g2)):
        for a in members:
            for _ in range(rng.randint(2, 4)):
                logins.append((T0 + timedelta(seconds=rng.randint(0, 61 * 86400 - 1)), a, dev_id[shared[key]]))
    logins.sort()
    login_rows = [[f"L{i + 1:05}", a, d, ts(t)] for i, (t, a, d) in enumerate(logins)]

    # 調査案件と調査メモ（GraphRAG の題材）
    name = {a: by_id[owner[a]][1] for a in ids}
    cases = [("CASE-1001", mules[0], "多数の口座からの入金が集中", "HIGH"),
             ("CASE-1002", mules[1], "多数の口座からの入金が集中", "HIGH"),
             ("CASE-1003", rings[5][0], "高額の送金が複数の口座を経由して戻る", "HIGH"),
             ("CASE-1004", g1[0], "異なる名義人が同じ端末からログイン", "MEDIUM"),
             ("CASE-1005", two[0], "制裁対象国に住む顧客の口座", "HIGH")]
    case_rows = [[c, a, t, "OPEN", p, ts(datetime(2026, 12, 1, 9) + timedelta(hours=3 * i))]
                 for i, (c, a, t, p) in enumerate(cases)]
    gift_name = by_id[gift_sender][1]
    notes = [
        ("CASE-1001", f"口座{mules[0]}（名義：{name[mules[0]]}）には{indeg[mules[0]]}件の入金がある。"
                      "摘要はすべて、ギフトカード・電子ギフト・プリペイドカードの買取や購入に関するものである。"),
        ("CASE-1001", f"口座{mules[0]}への入金元の一つは、{gift_name}名義の口座{g2[0]}である。"),
        ("CASE-1001", f"口座{mules[0]}からの送金先は{len(outn[mules[0]])}口座に限られる。"),
        ("CASE-1002", f"口座{mules[1]}（名義：{name[mules[1]]}）にも、口座{mules[0]}と同じような買取の摘要の入金が"
                      f"{indeg[mules[1]]}件ある。二つの口座の間に直接の送金はない。"),
        ("CASE-1002", f"{name[mules[1]]}の届出住所は、架空の制裁対象国（XZ）にある。"),
        ("CASE-1003", "業務委託料の名目で、200万円を超える送金が5つの口座を順に経由し、最初の口座に戻っている。"
                      "経由するたびに4万円ずつ減っている。"),
        ("CASE-1003", "同じ形の高額の送金の輪が、ほかに3口座と4口座のものも見つかった。"),
        ("CASE-1004", f"口座{g1[0]}の名義人と、送金先の3つの口座の名義人は、それぞれ別人だが同じ端末からログインしている。"),
        ("CASE-1004", "同じ顧客が2つの口座を同じ端末から使うのは通常の利用で、調査の対象にしない。"),
        ("CASE-1005", f"顧客{owner[two[0]]}（{by_id[owner[two[0]]][1]}）は口座{two[0]}と口座{two[1]}を持つ。"
                      "届出住所は架空の制裁対象国（XZ）にある。"),
        ("CASE-1005", f"{gift_name}は、届出住所を架空の高リスク国（XY）に移したと申し出ている。"),
    ]
    note_rows = [[i + 1, c, text, "金融犯罪対策室", ts(datetime(2026, 12, 2, 10) + timedelta(hours=i))]
                 for i, (c, text) in enumerate(notes)]

    write("BANK_ACCOUNTS.csv", ["ID", "NAME", "BALANCE"], acct_rows)
    write("BANK_TRANSFERS.csv", ["TXN_ID", "SRC_ACCT_ID", "DST_ACCT_ID", "DESCRIPTION", "AMOUNT"], txn_rows)
    write("COUNTRIES.csv", ["COUNTRY_CODE", "COUNTRY_NAME", "RISK_CLASS"], COUNTRIES)
    write("CUSTOMERS.csv", ["CUSTOMER_ID", "FULL_NAME", "CUSTOMER_TYPE", "COUNTRY_CODE", "RISK_SCORE"], customers)
    write("ACCOUNT_OWNERS.csv", ["ACCOUNT_ID", "CUSTOMER_ID", "OWNER_ROLE"],
          [[a, owner[a], "PRIMARY"] for a in ids])
    write("DEVICES.csv", ["DEVICE_ID", "DEVICE_FINGERPRINT", "FIRST_SEEN_TS"], device_rows)
    write("LOGINS.csv", ["LOGIN_ID", "ACCOUNT_ID", "DEVICE_ID", "LOGIN_TS"], login_rows)
    write("INVESTIGATION_CASES.csv", ["CASE_ID", "ALERTED_ACCOUNT", "ALERT_TYPE", "CASE_STATUS", "PRIORITY", "CREATED_TS"],
          case_rows)
    write("CASE_NOTES.csv", ["NOTE_ID", "CASE_ID", "NOTE_TEXT", "CREATED_BY", "CREATED_TS"], note_rows)

    # 正解
    loops = sorted({s for s, d in edges if s == d})
    by_len = Counter(len(c) for c in natural)
    pr = pagerank(ids, edges)
    high = [c for c in cycles([(s, d) for s, d in edges if (s, d) in ring_amount], 5)]
    answers = {
        "rows": {"BANK_ACCOUNTS": len(acct_rows), "BANK_TRANSFERS": len(txn_rows), "COUNTRIES": len(COUNTRIES),
                 "CUSTOMERS": len(customers), "ACCOUNT_OWNERS": len(ids), "DEVICES": len(device_rows),
                 "LOGINS": len(login_rows), "INVESTIGATION_CASES": len(case_rows), "CASE_NOTES": len(note_rows)},
        "self_loops": loops,
        "duplicate_pairs": sum(1 for n in pair.values() if n > 1),
        "natural_cycles_by_accounts": {str(k): by_len[k] for k in sorted(by_len)},
        "high_amount_rings": {str(k): v for k, v in rings.items()},
        "high_amount_rings_found": [list(c) for c in high],
        "mules": mules,
        "in_degree_top5": top[:5],
        "pagerank_top5": [[a, round(pr[a], 6)] for a in sorted(pr, key=pr.get, reverse=True)[:5]],
        "gift_transfers": sum(1 for r in txn_rows if r[3] in GIFT),
        "shared_device": {"G1": {"device": dev_id[shared["G1"]], "accounts": g1},
                          "G2": {"device": dev_id[shared["G2"]], "accounts": g2}},
        "sanctioned_customers": sorted(sanctioned),
        "elevated_customers": sorted(elevated),
        "high_risk_customers_inferred": len(sanctioned) + len(elevated),
        "two_account_sanctioned": {"customer": owner[two[0]], "accounts": sorted(two)},
        "graphrag": {"question": f"口座{mules[0]}に送金している顧客のうち、架空の高リスク国に住むのは誰か",
                     "answer": gift_name, "customer": gift_sender, "account": g2[0]},
    }
    (DATA / "answers.json").write_text(json.dumps(answers, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(answers, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
