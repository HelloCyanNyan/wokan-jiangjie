#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 poem.json + part1/2/3 组装成 index.html（16 页精简版）：
   - 5 节各 1 页“特色精读页”（每页设计不同：炼字对比 / 三镜头 / 情绪转折 / 千年对话 / 生命宣言）
   - 22 点情绪曲线页、6 组连线配对页
   - 讲稿 notesData、行数据 LINES、题目 QUIZ
   - 毛玻璃底图内联为 data URI；重编号 data-slide
"""
import os, re, json, base64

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

# ---------- 22 行数据（情绪曲线 / 配对用） ----------
LINES = []
for st in P['stanzas']:
    for ln in st['lines']:
        LINES.append({
            'no': ln['no'], 't': hl(ln['t'], ln['hl']), 'emo': ln['emo'], 'tech': ln['tech'],
            'ana': ln['ana'], 'note': ln['note'], 'read': ln['read'], 'c': st['color'], 's': st['n'],
        })

# ---------- 页面顺序（16 页） ----------
PAGES = ['cover', 'scene', 'recite', 'author', 'original', 'st1', 'st2', 'st3', 'st4', 'st5',
         'emotion', 'match', 'bg', 'summary', 'call', 'end']
IDX = {name: i for i, name in enumerate(PAGES)}

def st_foot(audio, alabel, quiz_i, note_sec=40):
    return ('      <div class="st-foot" data-anim style="--d:.32s">\n'
            '        <button class="listen" data-audio="%s" data-label="%s"><span class="eq"><i></i><i></i><i></i><i></i></span>听讲解</button>\n'
            '        <button class="btn-quiz" data-quiz="%d">随堂一问 ✋</button>\n'
            '        <button class="btn-note" data-note="%d">✍️ 记笔记 %ds</button>\n'
            '      </div>') % (audio, alabel, quiz_i, note_sec, note_sec)

def st_page(name, n, title, bg, color, body):
    return '''  <section class="slide st-page %s" data-slide="0" data-stanza="%d" data-title="%s" data-note="40" style="--bgblur:url(assets/img/blur/%s.jpg);--emo:%s">
    <div class="bg"><img src="assets/img/web/%s.jpg" alt=""><div class="tint"></div><div class="veil veil-strong"></div></div>
    <div class="aura"><i></i><i></i></div>
    <div class="inner">
%s
    </div>
  </section>
''' % (name, n, esc(title), bg, color, bg, body)

ST = {st['n']: st for st in P['stanzas']}

# ---------- 第 1 节：炼字（吹 vs 揉） ----------
st1 = st_page('st1', 1, '第 1 节 · 只讲一个字：吹还是揉', 'cover', ST[1]['color'], '''      <div class="s-head">
        <span class="kicker" data-anim>第 1 节 · <b>炼字：一个字写活一片草</b><em class="st-no">01 / 05</em></span>
        <h2 class="title" data-anim style="--d:.06s">同一个画面：是「吹」过，还是「<span class="grad">揉</span>」过？</h2>
        <div class="lead" data-anim style="--d:.1s">先自己比一比：把“揉”换成“吹”，画面发生了什么变化？</div>
      </div>
      <div class="st1-wrap">
        <div class="swap-row">
          <button class="swap-card" data-swap-val="chui" data-anim style="--d:.14s">
            <span class="sw-tag">换成“吹”</span>
            <div class="sw-line">悄悄<span class="bigch">吹</span>过丰润的青草</div>
            <span class="sw-note">风很大，草被吹倒 —— 只剩下“风大”</span>
          </button>
          <button class="swap-card active" data-swap-val="rou" data-anim style="--d:.2s">
            <span class="sw-tag">穆旦写的是</span>
            <div class="sw-line">悄悄<span class="bigch">揉</span>过丰润的青草</div>
            <span class="sw-note">春风像一只手，轻轻按过青草</span>
          </button>
        </div>
        <div class="swap-bar" data-anim style="--d:.26s">
          <button class="swap-btn" data-swap="chui">「吹」</button>
          <button class="swap-btn on" data-swap="rou">「揉」</button>
          <button class="btn-primary" data-advance data-done="✓ 记住这个字">看答案：为什么用「揉」</button>
        </div>
        <div class="step off st-ans" data-sfx="reveal"><span class="ans-tag">答案</span>「揉」比「吹」多了一份<b>温柔和怜爱</b>：风像有了一只手，轻轻按过草叶，草才显得“丰润”，诗人的喜欢也藏在这个字里。<br><span class="ans-tag">方法</span>炼字题三步：<b>换词比较 → 说出画面 → 说出情感</b>。</div>
      </div>
''' + st_foot(ST[1]['audio'], ST[1]['audioLabel'], 0))

# ---------- 第 2 节：镜头往上（三镜头切换） ----------
st2 = st_page('st2', 2, '第 2 节 · 镜头往上：三个镜头', 'birds', ST[2]['color'], '''      <div class="s-head">
        <span class="kicker" data-anim>第 2 节 · <b>写景：镜头从地上抬到天上</b><em class="st-no">02 / 05</em></span>
        <h2 class="title" data-anim style="--d:.06s">三个镜头越看越高，画面越看越<span class="grad">安静</span></h2>
        <div class="lead" data-anim style="--d:.1s">依次点三个镜头，注意每句里最用力的那个字。</div>
      </div>
      <div class="st2-wrap">
        <div class="lens-tabs" data-anim style="--d:.14s">
          <button class="lens-btn on" data-lens="0"><b>①</b> 飞鸟</button>
          <button class="lens-btn" data-lens="1"><b>②</b> 晴空</button>
          <button class="lens-btn" data-lens="2"><b>③</b> 流云 · 大地</button>
        </div>
        <div class="lens-stage glass" data-anim style="--d:.2s">
          <div class="lens-pane on" data-lens-pane="0">
            <div class="lens-quote">我看飞鸟<span class="hl">平展</span>着翅翼</div>
            <div class="lens-ana">“平展”而不“扇动”：鸟像一片滑翔的叶子 —— 动作慢了，画面就静了。</div>
          </div>
          <div class="lens-pane" data-lens-pane="1">
            <div class="lens-quote">静静<span class="hl">吸</span>入深远的晴空里</div>
            <div class="lens-ana">不说“飞”说“吸”：鸟像是被高远的天空吸了进去 —— 天有了吸力。</div>
          </div>
          <div class="lens-pane" data-lens-pane="2">
            <div class="lens-quote">流云慢慢<span class="hl">红晕</span>，大地<span class="hl">沉醉</span></div>
            <div class="lens-ana">云会脸红，大地会看呆（拟人）—— 其实是诗人自己看呆了。</div>
          </div>
        </div>
        <div class="swap-bar" data-anim style="--d:.26s">
          <span class="deep-hint">先依次点上面三个镜头</span>
          <button class="btn-primary" data-advance data-done="✓ 记住：吸">看答案：这一节的手法</button>
        </div>
        <div class="step off st-ans" data-sfx="reveal"><span class="ans-tag">答案</span>三个镜头一路向上：青草 → 飞鸟 → 晴空 → 流云。眼睛越看越高，心越看越静；<b>“吸”</b>是全诗最有名的炼字。</div>
      </div>
''' + st_foot(ST[2]['audio'], ST[2]['audioLabel'], 1))

# ---------- 第 3 节：一声“哦” ----------
st3 = st_page('st3', 3, '第 3 节 · 一声“哦”：情绪的拐弯', 'emo', ST[3]['color'], '''      <div class="s-head">
        <span class="kicker" data-anim>第 3 节 · <b>转折：全诗的分水岭</b><em class="st-no">03 / 05</em></span>
        <h2 class="title" data-anim style="--d:.06s">一声「哦」，诗人从“看风景”拐进了<span class="grad">“想人生”</span></h2>
        <div class="lead" data-anim style="--d:.1s">逐句点开 ①②③：看“哦”后面跟着的三种心情。</div>
      </div>
      <div class="st3-wrap">
        <div class="oh-badge" data-anim style="--d:.14s">哦</div>
        <div class="st3-lines">
          <div class="step st3-item" data-sfx="mystery"><b>① 哦，逝去的多少欢乐和忧戚</b><span>怅惘：欢乐也好，忧伤也好，都过去了</span></div>
          <div class="step off st3-item" data-sfx="mystery"><b>② 我枉然在你的心胸里描画！</b><span>不甘：想把春天画下来，却怎么都留不住</span></div>
          <div class="step off st3-item" data-sfx="reveal"><b>③ 哦！多少年来你丰润的生命<br>永在寂静的谐奏里勃发</b><span>赞叹：自然不出声，生命却一直在长</span></div>
        </div>
      </div>
      <div class="swap-bar" data-anim style="--d:.26s">
        <span class="deep-hint">再点 3 次：依次看 ② ③ 和结论</span>
        <button class="btn-primary" data-advance data-done="✓ 全诗在这里拐弯">看答案：为什么“哦”是转折</button>
      </div>
      <div class="step off st-ans" data-sfx="reveal"><span class="ans-tag">答案</span>一声“哦”，全诗从“看景”拐进“想人生”：人会老、欢乐会散，而自然的生命<b>永远在“寂静”里勃发</b>。这里的“你”，就是<b>大自然</b>。</div>
''' + st_foot(ST[3]['audio'], ST[3]['audioLabel'], 2))

# ---------- 第 4 节：千年对话 ----------
st4 = st_page('st4', 4, '第 4 节 · 千年对话：远古的哲人', 'clouds', ST[4]['color'], '''      <div class="s-head">
        <span class="kicker" data-anim>第 4 节 · <b>思理：把镜头拉远一千年</b><em class="st-no">04 / 05</em></span>
        <h2 class="title" data-anim style="--d:.06s">一千年前的哲人，和 20 岁的他，看的是<span class="grad">同一片天</span></h2>
        <div class="lead" data-anim style="--d:.1s">比一比左右两块：什么变了？什么一直没变？</div>
      </div>
      <div class="st4-wrap">
        <div class="dial">
          <div class="dial-side glass" data-anim style="--d:.14s">
            <span class="dial-era">远 古</span>
            <b>哲人</b>
            <div class="dial-p">怀着<span class="hl">热望</span><br>向你舒出咏赞的<span class="hl">叹息</span></div>
          </div>
          <div class="dial-mid" data-anim style="--d:.2s"><span>隔着千年</span><b>↔</b><span>同一颗心</span></div>
          <div class="dial-side glass now" data-anim style="--d:.26s">
            <span class="dial-era">如 今</span>
            <b>生命的静流</b>
            <div class="dial-p">随着季节的起伏<br><span class="hl">而飘逸</span></div>
          </div>
        </div>
        <div class="swap-bar" data-anim style="--d:.3s">
          <span class="deep-hint">先看左右两块，再揭晓</span>
          <button class="btn-primary" data-advance data-done="✓ 记住：静流">看答案：为什么写“远古的哲人”</button>
        </div>
        <div class="step off st-ans" data-sfx="reveal"><span class="ans-tag">答案</span>变的是人，不变的是那份“热望”：哲人只剩生命的静流，可面对自然的心是一样的 —— 这就是<b>跨越千年的共鸣</b>。“静流”是比喻：生命像一条安静的河，表面平静，底下从不停。</div>
      </div>
''' + st_foot(ST[4]['audio'], ST[4]['audioLabel'], 3))

# ---------- 第 5 节：生命宣言 ----------
st5 = st_page('st5', 5, '第 5 节 · 生命宣言：去吧，去吧', 'finale', ST[5]['color'], '''      <div class="s-head">
        <span class="kicker" data-anim>第 5 节 · <b>言志：全诗的高潮</b><em class="st-no">05 / 05</em></span>
        <h2 class="title" data-anim style="--d:.06s">全诗最高点：一句一句，把“看见”<span class="grad">喊出来</span></h2>
        <div class="lead" data-anim style="--d:.1s">一句一句点开，最后那句要背下来。</div>
      </div>
      <div class="st5-wrap">
        <div class="shout">
          <span class="step shout-1" data-sfx="boom">去吧，</span>
          <span class="step off shout-2" data-sfx="boom">去吧，</span>
          <span class="step off shout-3" data-sfx="boom">哦 生命的飞奔！</span>
        </div>
        <div class="step off st5-sub" data-sfx="reveal">像鸟的歌唱，云的流盼，树的摇曳 —— <b>排比三句</b>，节奏越来越快</div>
        <div class="step off st5-core" data-sfx="mystery">哦，让我的呼吸与自然<span class="hl">合流</span>！</div>
        <div class="step off st5-end" data-sfx="reveal">全诗中心句，必背 ｜ 像季节燃起花朵又把它吹熄 —— 热烈地开，坦然地落。</div>
      </div>
      <div class="swap-bar" data-anim style="--d:.3s">
        <span class="deep-hint">点 5 次，一句一句读到最后</span>
        <button class="btn-primary" data-advance data-done="✓ 全诗高潮">下一句 →</button>
      </div>
''' + st_foot(ST[5]['audio'], ST[5]['audioLabel'], 4))

stanza_pages_html = '\n'.join([st1, st2, st3, st4, st5])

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

sep = ''
st_end = {}; starts = {}
for si, st in enumerate(P['stanzas']):
    starts[si] = st['lines'][0]['no']
    st_end[si] = st['lines'][-1]['no']
for si in range(len(P['stanzas'])):
    a = starts[si] - 1; b = st_end[si] - 1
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

def panel_lite(ln):
    return ('<div class="op-emo"><span class="lbl">情感</span><b>%s</b></div>'
            '<div class="op-quote">%s</div>'
            '<div class="op-ana">%s</div>') % (esc(ln['emo']), ln['t'], esc(ln['ana']))

chunks = ''
jumps = [starts[si] for si in range(5)]   # 每节第一行的行号：1 / 5 / 9 / 13 / 17
chunk_def = [(0, jumps[0]), (1, jumps[2]), (2, jumps[3]), (3, jumps[4])]
for ci, cdef in enumerate(EM['chunks']):
    j = chunk_def[ci][1]
    chunks += '<button class="chunk" data-jump="%d"><b>%s</b><span>%s</span></button>' % (j, esc(cdef['s']), esc(cdef['t']))

emotion_page = '''  <section class="slide emo-page" data-slide="0" data-title="把握情感 · 情绪曲线" data-note="40" style="--bgblur:url(assets/img/blur/wind.jpg)">
    <div class="bg"><img src="assets/img/web/wind.jpg" alt=""><div class="tint"></div><div class="veil veil-strong"></div></div>
    <div class="aura"><i></i><i></i></div>
    <div class="inner">
      <div class="s-head">
        <span class="kicker" data-anim>10 · <b>梳理情感：把心情画成一条线</b></span>
        <h2 class="title" data-anim style="--d:.06s">五节诗，一条曲线：诗人的心情<span class="grad">怎么走</span> 🎢</h2>
        <div class="lead" data-anim style="--d:.1s">点曲线上的任意圆点，看那一句的情感；下面的四个按钮可以跳到对应诗节。</div>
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
          <div class="axis-note"><span>← 第 1 行 → 第 22 行</span><span>点任意圆点，看这一行的情感</span></div>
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
           panel0=panel_lite(LINES[0]), chunks=chunks, audio=EM['audio'], alabel=esc(EM['audioLabel']))

# ---------- 连线配对页 ----------
M = P['match']
HLS = ('揉', '绿潮', '吸', '红晕', '沉醉', '寂静的谐奏', '合流')
left_items = ''
for i, (l, r) in enumerate(M['pairs']):
    left_items += '<button class="m-item m-left-item" data-pair="%d" data-side="l">%s</button>' % (i, hl(l, [w for w in HLS if w in l] or [l]))
right_items = ''
for k in M['order']:
    right_items += '<button class="m-item m-right-item" data-pair="%d" data-side="r">%s</button>' % (k, esc(M['pairs'][k][1]))

match_page = '''  <section class="slide match-page" data-slide="0" data-title="意象与手法 · 连线配对" data-note="40" style="--bgblur:url(assets/img/blur/birds.jpg)">
    <div class="bg"><img src="assets/img/web/birds.jpg" alt=""><div class="tint"></div><div class="veil veil-strong"></div></div>
    <div class="aura"><i></i><i></i></div>
    <div class="inner">
      <div class="s-head">
        <span class="kicker" data-anim>11 · <b>手法：先说手法，再说效果</b></span>
        <h2 class="title" data-anim style="--d:.06s">六句诗，六种手法：把句子和手法<span class="grad">对上</span> 👆</h2>
        <div class="lead" data-anim style="--d:.1s">答题公式：<b>手法 + 内容 + 情感</b>。先点左边的诗句，再点右边对应的手法。</div>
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

# ---------- 讲稿 notesData（16 条） ----------
N = P['notes']
notes = [N['cover'], N['scene'], N['recite'], N['author'], N['original']]
for st in P['stanzas']:
    notes.append({'t': '第 %d 节 · %s' % (st['n'], st['theme']), 'tag': '精读 · 50 秒', 'body': st['script']})
notes += [N['emotion'], N['match'], N['bg'], N['summary'], N['call'], N['end']]
assert len(notes) == len(PAGES), (len(notes), len(PAGES))

QUIZ = []
for st in P['stanzas']:
    q = dict(st['quiz']); q['s'] = st['n']; QUIZ.append(q)

# ---------- 组装 ----------
p1 = open(os.path.join(HERE, 'part1_head.html'), encoding='utf-8').read()
p2 = open(os.path.join(HERE, 'part2_body.html'), encoding='utf-8').read()
p3 = open(os.path.join(HERE, 'part3_js.html'), encoding='utf-8').read()

p2 = p2.replace('<!--GEN:STANZA_PAGES-->', stanza_pages_html)
p2 = p2.replace('<!--GEN:EMOTION-->', emotion_page)
p2 = p2.replace('<!--GEN:MATCH-->', match_page)

p3 = p3.replace('/*GEN:NOTES*/[]', json.dumps(notes, ensure_ascii=False))
p3 = p3.replace('/*GEN:LINES*/[]', json.dumps(LINES, ensure_ascii=False))
p3 = p3.replace('/*GEN:QUIZ*/[]', json.dumps(QUIZ, ensure_ascii=False))

out = p1 + p2 + p3

cnt = [0]
def rn(m):
    v = cnt[0]; cnt[0] += 1
    return 'data-slide="%d"' % v
out = re.sub(r'data-slide="\d+"', rn, out)
assert cnt[0] == len(PAGES), (cnt[0], len(PAGES))

def blur_uri(m):
    fn = os.path.join(A, 'img', 'blur', m.group(1))
    b = base64.b64encode(open(fn, 'rb').read()).decode()
    return 'data:image/jpeg;base64,' + b
out = re.sub(r'assets/img/blur/([a-z0-9_-]+\.jpg)', lambda m: blur_uri(m), out)

open(os.path.join(PROJ, 'index.html'), 'w', encoding='utf-8').write(out)
print('pages:', len(PAGES), '| size: %.1f KB' % (len(out.encode()) / 1024))
