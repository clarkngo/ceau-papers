import html, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from content import GLOSS, QA, Q

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'defense-guide.html')  # the CEAU papers site copy
# Template = the last built page. Its CSS and scripts were cut from the defense-guide skill's GARCH example,
# whose line numbers have since moved, so we keep them from the built page and regenerate only the content.
T = open(OUT).read()
e = lambda s: html.escape(s, quote=False)
css = T[T.index('<style>\n') + 8 : T.index('\n</style>')]
EXTRA = """
  /* CEAU guide additions */
  .sw-card { font: inherit; color: var(--ink); background: var(--paper); text-align: left; cursor: pointer; }
  .sw-card[aria-pressed="true"] { border-color: var(--rev); box-shadow: inset 3px 0 0 var(--rev); background: var(--card); }
  .sw-card > span:last-child { color: var(--muted); font-size: 0.88rem; }
  select.search { width: 100%; font: 400 16px var(--body); padding: 10px 12px; border: 1px solid var(--line); border-radius: 8px; background: var(--card); color: var(--ink); }
  .viz .bx-mut { fill: var(--muted); opacity: 0.25; } .viz .bx-o { fill: var(--orig); } .viz .bx-loss { fill: var(--loss); } .viz .bx-good { fill: var(--good); }
  .viz .lbl.good { fill: var(--good); }
  .viz .lbl-in { font-size: 13px; font-weight: 600; fill: #fff; }
  .viz .bx-gov { fill: var(--tint); stroke: var(--line); }
  .viz .layer rect { fill: var(--card); stroke: var(--ink); stroke-width: 1.3; }
  .viz .lt { font-size: 13.5px; font-weight: 700; } .viz .ls { font-size: 12px; fill: var(--muted); }
  .viz .arr { stroke: var(--ink); stroke-width: 1.8; fill: none; } .viz .arr.dash { stroke-dasharray: 6 5; stroke: var(--rev); }
  .viz .ah2 { fill: var(--ink); }
  .ans .sayline { font-family: var(--display); font-size: 1.02rem; }
  .tbl table.map td, .tbl table.map th { white-space: normal; text-align: left; vertical-align: top; }
  h3.sub { font: 600 1.15rem var(--display); margin: 28px 0 10px; }
  blockquote.draft { margin: 8px 0 14px; padding: 14px 18px; border-left: 4px solid var(--rev); background: var(--tint); border-radius: 0 8px 8px 0; font-size: 0.97rem; line-height: 1.6; max-width: 76ch; }
  #novices .recipe { margin: 6px 0 10px; } #novices .recipe > div { font-family: var(--body); font-weight: 700; }
  #novices .tbl { margin: 8px 0 10px; }
"""
for rule in EXTRA.strip('\n').split('\n'):
    if rule.strip() and rule not in css:
        css += '\n' + rule

body = open(os.path.join(HERE, 'body.html')).read().replace('class="ah"/>', 'class="ah2"/>')

g = []
for cat, (name, items) in GLOSS.items():
    g.append(f'          <div class="group" data-group="{cat}">\n            <h3>{e(name)}</h3>')
    for t, aka, plain, inpaper, ask in items:
        akas = f' <span class="aka">{e(aka)}</span>' if aka else ''
        g.append(f'''            <article class="term" data-cat="{cat}">
              <h4>{e(t)}{akas}</h4>
              <p class="plain">{e(plain)}</p>
              <dl class="facets">
                <dt>In our paper</dt><dd>{e(inpaper)}</dd>
                <dt>If asked</dt><dd class="ask">{e(ask)}</dd>
              </dl>
            </article>''')
    g.append('          </div>')
body = body.replace('%%GLOSSARY%%', '\n'.join(g))

qa = []
for qq, tag, paras, say in QA:
    ps = ''.join(f'\n              <p>{p}</p>' for p in paras)
    qa.append(f'''          <details><summary><span>{e(qq)}</span><span class="lvl">{e(tag)}</span></summary>
            <div class="ans">{ps}
              <p class="sayline"><b>Say:</b> "{e(say)}"</p>
            </div></details>''')
body = body.replace('%%QA%%', '\n'.join(qa))
assert '%%' not in body

# iv card: use a recipe instead of invented bars
body = body.replace('<div class="hbars" id="ivBars"></div>', '''<div class="recipe">
              <div>Already known</div><p>The finished product's grade.</p>
              <div>Already known</div><p>An initial secure no-AI assessment.</p>
              <div>CEAU adds?</div><p>Only worth keeping if it improves prediction of delayed no-AI transfer after accounting for both of those (charter ¶99).</p>
            </div>''')

qjs = json.dumps({k: [{"q": a, "o": o, "a": i, "w": w} for a, o, i, w in v] for k, v in Q.items()}, ensure_ascii=False, indent=1).replace('</', '<\\/')
for k in Q:
    assert f'data-quiz="{k}"' in body, k
for k in [x.split('"')[0] for x in body.split('data-quiz="')[1:]]:
    assert k in Q, k

# Scripts: kept from the template page; only the quiz bank (var Q = {...};) is regenerated.
scripts = T[T.index('<script>\n(function () {\n  // ---------- Feel the framework'):T.rindex('</body>')].rstrip('\n')
qa_i = scripts.index('  var Q = {'); qa_j = scripts.index('};\n', qa_i) + 3
scripts = scripts[:qa_i] + '  var Q = ' + qjs + ';\n' + scripts[qa_j:]
assert 'tally();' in scripts and 'ceau-guide-open-v1' in scripts

head = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>CEAU Paper Defense Guide</title>
<meta name="description" content="Study guide for the sociomaterial CEAU paper (Research Charter V5 and Paper 1 master draft V2): concepts, labels, propositions, tough questions, a draft-consistency review and quizzes.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Spectral:wght@500;600;700&family=Public+Sans:ital,wght@0,400;0,500;0,600;0,700;1,400&family=JetBrains+Mono:wght@400;500&display=swap">
<style>
""" + css + "\n</style>\n</head>\n<body>\n"

body = body.replace('<a href="index.html">STC hub</a> · <a href="jim-paper-clark-workpack.html">Clark\'s work pack</a> · <a href="jim-ofarrell-collaboration.html">Collaboration</a>',
  '<a href="./">CEAU papers home</a> · <a href="https://clarkngo.github.io/stc-transformation/">STC hub</a> · <a href="https://clarkngo.github.io/stc-transformation/jim-paper-clark-workpack.html">Clark\'s work pack</a> · <a href="https://clarkngo.github.io/stc-transformation/jim-ofarrell-collaboration.html">Collaboration</a>')
open(OUT, 'w').write(head + body + "\n" + scripts + "\n</body>\n</html>\n")
print('wrote', OUT, sum(len(v) for v in Q.values()), 'quiz items,', sum(len(v[1]) for v in GLOSS.values()), 'terms,', len(QA), 'Q&A')
