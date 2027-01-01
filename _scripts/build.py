#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 poem.json + part1/2/3 组装成 index.html：
   - 生成 5 节：概览页(逐句点击高亮) + 逐句精讲页(每页 2 行，点击揭晓)
   - 生成 22 点情绪曲线页、6 组连线配对页
   - 生成讲稿 notesData、行数据 LINES、题目 QUIZ
   - 把毛玻璃底图 assets/img/blur/*.jpg 内联为 data URI（消除切页加载/解码造成的闪烁）
   - 重编号 data-slide
"""
import os, re, json, base64, math

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
A = os.path.join(PROJ, 'assets')
P = json.load(open(os.path.join(HERE, 'poem.json'), encoding='utf-8'))

def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def hl(text, words):
    marks = []
    for w in words or []:
        i = text.find(w)
        if i >= 0:
            marks.append((i, i + len(w)))
    marks.sort()
    res, pos = '', 0
    for a, b in marks:
        if a < pos:
            continue
        res += esc(text[pos:a]) + '<span class="hl">' + esc(text[a:b]) + '</span>'
        pos = b
    return res + esc(text[pos:])

# ---------- 页面索引 ----------
pages = ['cover', 'scene', 'recite', 'author', 'original']
sp = []   # (kind, stanza_idx, line_idxs, page_index)
idx = len(pages) - 1
for si, st in enumerate(P['stanzas']):
    idx += 1
    sp.append(('ov', si, None, idx))
    ls = st['lines']
    for k in range(0, len(ls), 2):
        idx += 1
        sp.append(('deep', si, ls[k:k + 2], idx))
for name in ('emotion', 'match', 'bg', 'summary', 'call', 'end'):
    idx += 1
    pages.append(name)
stanza_first = {si: [x for x in sp if x[0] == 'ov' and x[1] == si][0][3] for si in range(len(P['stanzas']))}
stanza_ov_idx = stanza_first

# ---------- 逐句行数据 ----------
LINES = []
for si, st in enumerate(P['stanzas']):
    for ln in st['lines']:
        LINES.append({
            'no': ln['no'], 't': hl(ln['t'], ln['hl']), 'emo': ln['emo'], 'tech': ln['tech'],
            'ana': ln['ana'], 'note': ln['note'], 'read': ln['read'], 'c': st['color'], 's': st['n'],
        })

# ---------- 概览页 ----------
def panel_html(ln, color):
    tech = ''.join('<i>%s</i>' % esc(x) for x in ln['tech'])
    return (
        '<div class="op-emo"><span class="lbl">情感</span><b>%s</b></div>'
        '<div class="op-quote">%s</div>'
        '<div class="op-tech"><span class="lbl">手法</span>%s</div>'
        '<div class="op-ana">%s</div>'
        '<div class="op-note">✍️ <b>笔记</b>：%s</div>'
        '<div class="op-read">🎙 <b>朗读</b>：%s</div>'
    ) % (esc(ln['emo']), hl(ln['t'], ln['hl']), tech, esc(ln['ana']), esc(ln['note']), esc(ln['read']))

def stanza_bg(name):
    return '<div class="bg"><img src="assets/img/web/%s.jpg" alt=""><div class="tint"></div><div class="veil veil-strong"></div></div>' % name

def aura():
    return '<div class="aura"><i></i><i></i></div>'

def ov_page(si, st, idx):
    L = st['lines']
    btns = []
    for k, ln in enumerate(L):
        btns.append(
            '<button class="line-btn%s" data-line="%d"><span class="ln">%02d</span><span class="lt">%s</span><span class="ln-emo">%s</span></button>'
            % (' on' if k == 0 else '', ln['no'], ln['no'], hl(ln['t'], ln['hl']), esc(ln['emo']))
        )
    btn_html = '\n          '.join(btns)
    nxt = [x for x in sp if x[0] == 'deep' and x[1] == si][0][3]
    return '''  <section class="slide st-ov" data-slide="{idx}" data-stanza="{n}" data-title="第 {n} 节 · 逐句品读" data-note="50" style="--bgblur:url(assets/img/blur/{img}.jpg);--emo:{color}">
    {bg}
    {aura}
    <div class="inner">
      <div class="s-head">
        <span class="kicker" data-anim>第 {n} 节 · <b>逐句品读</b><em class="st-no">{n2} / 05</em></span>
        <h2 class="title" data-anim style="--d:.06s">{theme} <span class="grad">· {sub}</span></h2>
      </div>
      <div class="ov-grid">
        <div class="ov-lines glass" data-anim style="--d:.14s">
          {btns}
          <div class="ov-hint">👆 点任意一句 → 右边立刻显示它的情感 · 手法 · 赏析</div>
        </div>
        <div class="ov-panel glass" data-anim style="--d:.22s">
          {panel}
        </div>
      </div>
      <div class="ov-foot" data-anim style="--d:.3s">
        <button class="mystery" data-mystery><i>🤔 本节情感是什么？点我揭晓</i><span>{key}</span></button>
        <button class="listen" data-audio="{audio}" data-label="{audioLabel}"><span class="eq"><i></i><i></i><i></i><i></i></span>听本节讲解</button>
        <button class="btn-note" data-note="40">✍️ 记笔记 40s</button>
        <button class="btn-ghost" data-goto="{nxt}">进入逐句精讲 →</button>
      </div>
    </div>
  </section>
'''.format(idx=idx, n=st['n'], n2='%02d' % st['n'], img=st['img'], color=st['color'], bg=stanza_bg(st['img']), aura=aura(),
           theme=esc(st['theme']), sub=esc(st['sub']), btns=btn_html, panel=panel_html(L[0], st['color']),
           key=esc(st['key']), audio=st['audio'], audioLabel=esc(st['audioLabel']), nxt=nxt)

# ---------- 精讲页 ----------
CIRC = '①②③④⑤⑥'
def deep_page(si, st, lines, idx, part, total_parts):
    cards = []
    for k, ln in enumerate(lines):
        no = ln['no']
        tech = ''.join('<i>%s</i>' % esc(x) for x in ln['tech'])
        cards.append('''        <div class="deep-card glass masked" data-line="{no}" data-anim style="--emo:{color};--d:{d}s" role="button" tabindex="0">
          <span class="dc-no">{no2}</span>
          <div class="dc-main">
            <div class="dc-top">
              <div class="dc-quote">{t}</div>
              <div class="dc-read">🎙 {read}</div>
            </div>
            <div class="dc-reveal">
              <div class="dc-emo"><span class="lbl">情感</span><b>{emo}</b></div>
              <div class="dc-tech"><span class="lbl">手法</span>{tech}</div>
              <div class="dc-ana">{ana}</div>
              <div class="dc-note">✍️ <b>笔记</b>：{note}</div>
            </div>
          </div>
          <div class="dc-mask"><span>👆 点一下，揭晓情感 · 手法 · 赏析</span></div>
        </div>'''.format(no=no, no2='%02d' % no, color=st['color'], d='.12' if k == 0 else '.2', t=hl(ln['t'], ln['hl']),
                          read=esc(ln['read']), emo=esc(ln['emo']), tech=tech, ana=esc(ln['ana']), note=esc(ln['note'])))
    card_html = '\n'.join(cards)
    l0, l1 = lines[0]['no'], lines[-1]['no']
    rng = '第 %d 行' % l0 if l0 == l1 else '第 %d–%d 行' % (l0, l1)
    return '''  <section class="slide st-deep" data-slide="{idx}" data-stanza="{n}" data-title="第 {n} 节 · 逐句精讲 {circ}" data-note="40" style="--bgblur:url(assets/img/blur/{img}.jpg);--emo:{color}">
    {bg}
    {aura}
    <div class="inner">
      <div class="s-head s-head-sm">
        <span class="kicker" data-anim>第 {n} 节 · <b>逐句精讲 {circ}</b><em class="st-no">{rng}</em></span>
        <h2 class="title" data-anim style="--d:.06s">{theme} · <span class="grad">逐字拆解</span></h2>
      </div>
      <div class="deep-grid">
{cards}
      </div>
      <div class="deep-foot" data-anim style="--d:.3s">
        <button class="deep-all btn-ghost">✨ 全部揭晓</button>
        <button class="btn-quiz" data-quiz="{qi}">随堂一问 ✋</button>
        <span class="deep-hint">先读原句 → 点卡片揭晓情感 · 手法 · 赏析 → 看懂了再点下一句</span>
      </div>
    </div>
  </section>
'''.format(idx=idx, n=st['n'], img=st['img'], color=st['color'], bg=stanza_bg(st['img']), aura=aura(),
           circ=CIRC[(part) % 6], rng=rng, theme=esc(st['theme']), cards=card_html, qi=si)

stanza_html = []
for kind, si, lines, pidx in sp:
    st = P['stanzas'][si]
    if kind == 'ov':
        stanza_html.append(ov_page(si, st, pidx))
    else:
        parts = [x for x in sp if x[0] == 'deep' and x[1] == si]
        part = parts.index((kind, si, lines, pidx))
        stanza_html.append(deep_page(si, st, lines, pidx, part, len(parts)))

# ---------- 情绪曲线页 ----------
EM = P['emotion']
lv = EM['levels']
W, H = 1160, 430
x0, x1 = 56, 1104
ys = [372 - v * 3.0 for v in lv]
xs = [x0 + i * (x1 - x0) / (len(lv) - 1) for i in range(len(lv))]

def smooth(pts):
    d = 'M%.1f,%.1f' % pts[0]
    for i in range(len(pts) - 1):
        p0 = pts[max(i - 1, 0)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(i + 2, len(pts) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += ' C%.1f,%.1f %.1f,%.1f %.1f,%.1f' % (c1[0], c1[1], c2[0], c2[1], p2[0], p2[1])
    return d

pts = list(zip(xs, ys))
line_d = smooth(pts)
area_d = line_d + ' L%.1f,396 L%.1f,396 Z' % (x1, x0)

# 节分隔线 / 标签
sep = ''
st_end = {}
for si, st in enumerate(P['stanzas']):
    for ln in st['lines']:
        st_end[si] = ln['no']
starts = {si: st['lines'][0]['no'] for si, st in enumerate(P['stanzas'])}
for si in range(len(P['stanzas'])):
    a = starts[si] - 1
    b = st_end[si] - 1
    if si > 0:
        xm = (xs[a] + xs[a - 1]) / 2
        sep += '<line x1="%.1f" y1="34" x2="%.1f" y2="392" stroke="rgba(255,255,255,.18)" stroke-width="1.5" stroke-dasharray="6 8"/>' % (xm, xm)
    xm = (xs[a] + xs[b]) / 2
    sep += '<text x="%.1f" y="22" text-anchor="middle" class="egrp">第 %d 节</text>' % (xm, si + 1)

grid = ''
for gy, lab in ((96, '激昂'), (176, '沉醉'), (256, '思索'), (336, '低沉')):
    grid += '<line x1="40" y1="%d" x2="1120" y2="%d" stroke="rgba(255,255,255,.12)" stroke-width="1"/><text x="10" y="%d" class="ey">%s</text>' % (gy, gy, gy + 5, lab)

nodes = ''
for i, ln in enumerate(LINES):
    col = ln['c']
    nodes += ('<g class="enode%s" data-line="%d"><circle class="hit" cx="%.1f" cy="%.1f" r="20" fill="transparent"/>'
              '<circle class="halo" cx="%.1f" cy="%.1f" r="14" fill="%s" opacity=".18"/>'
              '<circle class="dot" cx="%.1f" cy="%.1f" r="7" fill="%s" stroke="#fff" stroke-width="2.5"/>'
              '<text class="elno" x="%.1f" y="%.1f" text-anchor="middle">%02d</text></g>') % (
        ' on' if i == 0 else '', ln['no'], xs[i], ys[i], xs[i], ys[i], col, xs[i], ys[i], col, xs[i], ys[i] + 24, ln['no'])

chunks = ''
jumps = [LINES[0]['no']]
for si in range(1, len(P['stanzas'])):
    jumps.append(starts[si])
# 4 个 chunk，对应：1–2 节 / 3 节 / 4 节 / 5 节
chunk_def = [(0, [0, 1], jumps[0]), (1, [2], jumps[2]), (2, [3], jumps[3]), (3, [4], jumps[4])]
for ci, cdef in enumerate(EM['chunks']):
    j = chunk_def[ci][2]
    chunks += '<button class="chunk" data-jump="%d"><b>%s</b><span>%s</span></button>' % (j, esc(cdef['s']), esc(cdef['t']))

emotion_page = '''  <section class="slide emo-page" data-slide="0" data-title="把握诗歌情感 · 情绪曲线" data-note="40" style="--bgblur:url(assets/img/blur/wind.jpg)">
    <div class="bg"><img src="assets/img/web/wind.jpg" alt=""><div class="tint"></div><div class="veil veil-strong"></div></div>
    <div class="aura"><i></i><i></i></div>
    <div class="inner">
      <div class="s-head">
        <span class="kicker" data-anim>把握情感 · <b>22 行情绪曲线</b></span>
        <h2 class="title" data-anim style="--d:.06s">每一行，都有它的<span class="grad">温度</span> 🌡️</h2>
      </div>
      <div class="emo-grid">
        <div class="glass chart-card" data-anim style="--d:.14s">
          <svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid meet" id="emoSvg">
            <defs>
              <linearGradient id="egrad" x1="0" y1="0" x2="1" y2="0">
                <stop offset="0%" stop-color="#c6ff5e"/><stop offset="25%" stop-color="#2ef2e6"/><stop offset="50%" stop-color="#35d6ff"/><stop offset="75%" stop-color="#3dffa0"/><stop offset="100%" stop-color="#ffe066"/>
              </linearGradient>
              <linearGradient id="earea" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#2ef2e6" stop-opacity=".34"/><stop offset="100%" stop-color="#2ef2e6" stop-opacity="0"/>
              </linearGradient>
            </defs>
            {grid}
            {sep}
            <path class="earea" fill="url(#earea)" d="{area}"/>
            <path class="eline" stroke="url(#egrad)" d="{line}"/>
            {nodes}
          </svg>
          <div class="axis-note"><span>← 诗歌推进：第 1 行 → 第 22 行</span><span>点击任意圆点，看这一行的情感与解析</span></div>
        </div>
        <div class="emo-side">
          <div class="ov-panel glass" id="ecDetail" data-anim style="--d:.22s;--emo:{color0}">
            {panel0}
          </div>
          <div class="emo-chunks" data-anim style="--d:.28s">{chunks}</div>
          <div class="s8-actions" data-anim style="--d:.34s">
            <button class="listen" data-audio="{audio}" data-label="{alabel}"><span class="eq"><i></i><i></i><i></i><i></i></span>听情感梳理</button>
            <button class="btn-note" data-note="20">✍️ 记笔记 20s</button>
          </div>
        </div>
      </div>
    </div>
  </section>
'''.format(W=W, H=H, grid=grid, sep=sep, area=area_d, line=line_d, nodes=nodes, color0=LINES[0]['c'],
           panel0=panel_html(P['stanzas'][0]['lines'][0], LINES[0]['c']), chunks=chunks,
           audio=EM['audio'], alabel=esc(EM['audioLabel']))

# ---------- 连线配对页 ----------
M = P['match']
left_items = ''
for i, (l, r) in enumerate(M['pairs']):
    left_items += '<button class="m-item m-left-item" data-pair="%d" data-side="l">%s</button>' % (i, hl(l, [w for w in ('揉', '绿潮', '吸', '红晕', '沉醉', '寂静的谐奏', '合流') if w in l] or [l]))
right_items = ''
for k in M['order']:
    right_items += '<button class="m-item m-right-item" data-pair="%d" data-side="r">%s</button>' % (k, esc(M['pairs'][k][1]))

match_page = '''  <section class="slide match-page" data-slide="0" data-title="意象与手法 · 连线配对" data-note="40" style="--bgblur:url(assets/img/blur/birds.jpg)">
    <div class="bg"><img src="assets/img/web/birds.jpg" alt=""><div class="tint"></div><div class="veil veil-strong"></div></div>
    <div class="aura"><i></i><i></i></div>
    <div class="inner">
      <div class="s-head">
        <span class="kicker" data-anim>意象与手法 · <b>连线配对</b></span>
        <h2 class="title" data-anim style="--d:.06s">一句诗，配一个手法 —— <span class="grad">你行你上</span> 👆</h2>
      </div>
      <div class="match-grid">
        <div class="m-col glass" data-anim style="--d:.14s">
          <h3>📖 诗中的句子</h3>
          {left}
        </div>
        <div class="m-mid" data-anim style="--d:.2s"><span>先点左<br>再点右<br><b>↔</b></span></div>
        <div class="m-col glass" data-anim style="--d:.26s">
          <h3>🧠 手法 · 效果</h3>
          {right}
        </div>
      </div>
      <div class="match-foot" data-anim style="--d:.32s">
        <span class="m-progress" id="mProgress">已配对 0 / 6</span>
        <span class="m-msg" id="mMsg">点一句诗，再点右边它的手法</span>
        <button class="listen" data-audio="{audio}" data-label="{alabel}"><span class="eq"><i></i><i></i><i></i><i></i></span>听手法盘点</button>
        <button class="btn-note" data-note="20">✍️ 记笔记 20s</button>
      </div>
    </div>
  </section>
'''.format(left=left_items, right=right_items, audio=M['audio'], alabel=esc(M['audioLabel']))

# ---------- 讲稿 notesData ----------
N = P['notes']
def note_of(kind):
    return N[kind]
notes = [N['cover'], N['scene'], N['recite'], N['author'], N['original']]
for kind, si, lines, pidx in sp:
    st = P['stanzas'][si]
    if kind == 'ov':
        quick = '\n'.join('%02d %s —— %s｜%s' % (ln['no'], ln['t'], ln['emo'], '＋'.join(ln['tech'])) for ln in st['lines'])
        body = st['script'] + '\n\n【逐句速览】\n' + quick + '\n\n（页面上逐句点击，说到哪句点哪句；点“本节情感”让学生先猜再揭晓。）'
        notes.append({'t': '第 %d 节 · 逐句品读' % st['n'], 'tag': '品读 · 60 秒', 'body': body})
    else:
        parts = [x for x in sp if x[0] == 'deep' and x[1] == si]
        part = parts.index((kind, si, lines, pidx))
        segs = []
        for ln in lines:
            segs.append('▍%02d %s\n情感：%s｜手法：%s\n朗读：%s\n赏析：%s\n笔记：%s' % (
                ln['no'], ln['t'], ln['emo'], '、'.join(ln['tech']), ln['read'], ln['ana'], ln['note']))
        body = '\n\n'.join(segs) + '\n\n（进入本页先让学生读原句 → 点击卡片揭晓 → 点“随堂一问”带全班做一道题。）'
        notes.append({'t': '第 %d 节 · 逐句精讲 %s' % (st['n'], CIRC[part % 6]), 'tag': '逐句 · 50 秒', 'body': body})
notes += [N['emotion'], N['match'], N['bg'], N['summary'], N['call'], N['end']]
assert len(notes) == idx + 1, (len(notes), idx + 1)

QUIZ = []
for st in P['stanzas']:
    q = dict(st['quiz']); q['s'] = st['n']; QUIZ.append(q)

# ---------- 组装 ----------
p1 = open(os.path.join(HERE, 'part1_head.html'), encoding='utf-8').read()
p2 = open(os.path.join(HERE, 'part2_body.html'), encoding='utf-8').read()
p3 = open(os.path.join(HERE, 'part3_js.html'), encoding='utf-8').read()

p2 = p2.replace('<!--GEN:STANZA_PAGES-->', '\n'.join(stanza_html))
p2 = p2.replace('<!--GEN:EMOTION-->', emotion_page)
p2 = p2.replace('<!--GEN:MATCH-->', match_page)

p3 = p3.replace('/*GEN:NOTES*/[]', json.dumps(notes, ensure_ascii=False))
p3 = p3.replace('/*GEN:LINES*/[]', json.dumps(LINES, ensure_ascii=False))
p3 = p3.replace('/*GEN:QUIZ*/[]', json.dumps(QUIZ, ensure_ascii=False))

out = p1 + p2 + p3

# 重编号 data-slide
cnt = [0]
def rn(m):
    v = cnt[0]; cnt[0] += 1
    return 'data-slide="%d"' % v
out = re.sub(r'data-slide="\d+"', rn, out)
assert cnt[0] == idx + 1, (cnt[0], idx + 1)

# 内联 blur 底图 -> data URI
def blur_uri(m):
    fn = os.path.join(A, 'img', 'blur', m.group(1))
    b = base64.b64encode(open(fn, 'rb').read()).decode()
    return 'data:image/jpeg;base64,' + b
out = re.sub(r'assets/img/blur/([a-z0-9_-]+\.jpg)', lambda m: blur_uri(m), out)

open(os.path.join(PROJ, 'index.html'), 'w', encoding='utf-8').write(out)
print('pages:', idx + 1, '| size: %.1f KB' % (len(out.encode()) / 1024))
print('stanza pages:', [(k, s + 1, i) for k, s, l, i in sp][:6], '...')
