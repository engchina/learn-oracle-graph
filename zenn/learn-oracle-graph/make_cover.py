# Zenn 用カバー（500x700）。口座と送金は data/BANK_TRANSFERS.csv の実データ
import csv,math,random,sys
random.seed(7)
E={(r['SRC_ACCT_ID'],r['DST_ACCT_ID']) for r in csv.DictReader(open('data/BANK_TRANSFERS.csv',encoding='utf-8-sig'))}
ring=['218','312','666']; redge={('218','312'),('312','666'),('666','218')}
assert redge<=E
adj={}
for a,b in E: adj.setdefault(a,set()).add(b); adj.setdefault(b,set()).add(a)
nodes=list(ring)
for r in ring: nodes+= [n for n in sorted(adj[r],key=int) if n not in nodes][:8]
for n in nodes[3:]:
    if len(nodes)>=62: break
    nodes+=[m for m in sorted(adj[n],key=int) if m not in nodes][:2]
S=set(nodes); ed=[(a,b) for a,b in E if a in S and b in S and a!=b]; ed.sort()
fix={'218':(250,372),'312':(352,545),'666':(148,545)}
P={n:fix.get(n) or (random.uniform(0,500),random.uniform(300,700)) for n in nodes}
for it in range(500):
    F={n:[0,0] for n in nodes}
    for i,a in enumerate(nodes):
        for b in nodes[i+1:]:
            dx=P[a][0]-P[b][0]; dy=P[a][1]-P[b][1]; d=math.hypot(dx,dy) or 1; f=min(2600/d/d*8,30)*(2.2 if a in fix or b in fix else 1)
            for n,s in((a,1),(b,-1)): F[n][0]+=s*dx/d*f; F[n][1]+=s*dy/d*f
    for a,b in ed:
        dx=P[a][0]-P[b][0]; dy=P[a][1]-P[b][1]; d=math.hypot(dx,dy) or 1; f=(d-85)*.035
        F[a][0]-=dx/d*f;F[a][1]-=dy/d*f;F[b][0]+=dx/d*f;F[b][1]+=dy/d*f
    for n in nodes:
        x,y=P[n]
        top=335+26*math.sin(x/47)+14*math.sin(x/19+1)
        if y<top: F[n][1]+=(top-y)*.9
        if y>740: F[n][1]-=(y-740)*.9
        if x<-40: F[n][0]+=(-40-x)*.9
        if x>540: F[n][0]-=(x-540)*.9
        for a,b in redge:
            (x1,y1),(x2,y2)=fix[a],fix[b]; L=(x2-x1)**2+(y2-y1)**2
            k=max(0,min(1,((x-x1)*(x2-x1)+(y-y1)*(y2-y1))/L)); qx,qy=x-x1-k*(x2-x1),y-y1-k*(y2-y1); d=math.hypot(qx,qy) or 1
            if d<52: F[n][0]+=qx/d*(52-d)*.8; F[n][1]+=qy/d*(52-d)*.8
    t=1-it/520
    for n in nodes:
        if n in fix: continue
        x=P[n][0]+max(-9,min(9,F[n][0]))*t; y=P[n][1]+max(-9,min(9,F[n][1]))*t
        P[n]=(x,y)
def gap(n):  # 輪の辺までの距離と、離れる向き
    x,y=P[n]; best=(1e9,0,0)
    for a,b in redge:
        (x1,y1),(x2,y2)=fix[a],fix[b]; k=max(0,min(1,((x-x1)*(x2-x1)+(y-y1)*(y2-y1))/((x2-x1)**2+(y2-y1)**2)))
        qx,qy=x-x1-k*(x2-x1),y-y1-k*(y2-y1); best=min(best,(math.hypot(qx,qy),qx,qy))
    return best
for n in nodes[3:]:
    for _ in range(20):
        d,qx,qy=gap(n)
        if d>=24: break
        P[n]=(P[n][0]+qx/(d or 1)*(24.5-d),P[n][1]+qy/(d or 1)*(24.5-d))
    assert gap(n)[0]>=20,(n,gap(n))
o=[]; w=o.append
w('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 700" width="500" height="700" font-family="\'Noto Sans CJK JP\',\'Noto Sans JP\',\'Yu Gothic\',sans-serif">')
w('<defs><linearGradient id="bg" x1="0" y1="0" x2="0.35" y2="1"><stop offset="0" stop-color="#13594a"/><stop offset="1" stop-color="#0a2e27"/></linearGradient>'
  '<radialGradient id="sun"><stop offset="0" stop-color="#b9d98a" stop-opacity=".30"/><stop offset="1" stop-color="#b9d98a" stop-opacity="0"/></radialGradient>'
  '<marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="4.2" markerHeight="4.2" orient="auto"><path d="M0,0L10,5L0,10z" fill="#ff7a4d"/></marker></defs>')
w('<rect width="500" height="700" fill="url(#bg)"/>')
for x,y,r in((455,20,210),(330,330,150),(60,430,120),(430,620,150),(150,690,130)): w(f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#sun)"/>')
for a,b in ed:
    if (a,b) in redge or math.dist(P[a],P[b])>175: continue  # 長い線は省く（見やすさのため）
    w('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#cfe6c4" stroke-opacity=".34" stroke-width="1.2"/>'%(*P[a],*P[b]))
for n in nodes[3:]:
    r=4+min(len(adj[n]&S),6)*.9
    w('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#f3e6a6" fill-opacity=".88"/>'%(*P[n],r))
R=33
for a,b in sorted(redge):
    (x1,y1),(x2,y2)=P[a],P[b]; d=math.hypot(x2-x1,y2-y1); ux,uy=(x2-x1)/d,(y2-y1)/d
    w(f'<line x1="{x1+ux*(R+3):.1f}" y1="{y1+uy*(R+3):.1f}" x2="{x2-ux*(R+5):.1f}" y2="{y2-uy*(R+5):.1f}" stroke="#ff7a4d" stroke-width="6" marker-end="url(#ar)"/>')
for n in ring:
    x,y=P[n]; w(f'<circle cx="{x}" cy="{y}" r="{R}" fill="#fffdf2" stroke="#ff7a4d" stroke-width="5"/><text x="{x}" y="{y+8}" text-anchor="middle" font-size="23" font-weight="700" fill="#0b3329">{n}</text>')
w('<text x="36" y="80" font-size="33" font-weight="700" fill="#fffdf2">手を動かして学ぶ</text>')
w('<text x="33" y="158" font-size="69" font-weight="900" fill="#fffdf2" textLength="432" lengthAdjust="spacingAndGlyphs">Oracle Graph</text>')
w('<rect x="36" y="184" width="56" height="5" fill="#ff7a4d"/>')
w('<text x="36" y="226" font-size="21" font-weight="500" fill="#f3e6a6">こもれび銀行の不正送金をたどる</text>')
w('<text x="36" y="258" font-size="18" fill="#d9ead0">SQL/PGQ・Graph Studio・RDF・生成 AI</text>')
w('</svg>')
open('zenn/learn-oracle-graph/cover.svg','w',encoding='utf-8',newline='\n').write('\n'.join(o)); print(len(nodes),len(ed))
