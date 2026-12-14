import html, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from content import GLOSS, QA, Q

HERE = os.path.dirname(os.path.abspath(__file__))
EX = os.path.expanduser('~/.claude/skills/defense-guide/reference/example-garch-defense-guide.html')
OUT = '/Users/clark/stc-transformation/ceau-paper-defense-guide.html'
L = open(EX).read().split('\n')
def lines(a, b): return '\n'.join(L[a-1:b])
e = lambda s: html.escape(s, quote=False)

css = lines(15, 360)  # inside <style>, without the tags
assert L[13].strip() == '<style>' and L[360].strip() == '</style>'
css = css.replace("/* Layout: a study binder. Sticky contents rail on the left (desktop), one reading column;\n     original model = blue, revised model = orange, a breach/loss = red. */",
 "/* Layout: a study binder. Sticky contents rail on the left (desktop), one reading column;\n     Research Charter = blue, master draft manuscript = orange, a failure/missing cost = red. */")
css += """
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
"""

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

script1 = """<script>
(function () {
  // ---------- Feel the framework: the charter's mango-pricing example ----------
  var on = [false, false, false, false];
  var cards = Array.prototype.slice.call(document.querySelectorAll("#stageSwitches .sw-card"));
  var setting = document.getElementById("setting");
  var PRE = { copy: [0, 0, 0, 0], "catch": [1, 1, 0, 0], full: [1, 1, 1, 1] };
  var CH = {
    laptop: "Evidence channel: a chat log, an annotated AI response and written reasoning. Watch for gaming: a typed reflection can itself be polished by AI (poor-fit criterion 6), so corroborate it.",
    phone: "Evidence channel: a short voice explanation and a locally completed task. A rubric that demands a written chat record would exclude this learner (P5, poor-fit criterion 4).",
    elder: "Evidence channel: how the community knowledge holder's advice changed the price, and why the final choice is legitimate. Deferring respectfully can show judgment as well as a direct critique (P3, poor-fit criterion 5)."
  };
  function render() {
    cards.forEach(function (c, i) { c.setAttribute("aria-pressed", on[i] ? "true" : "false"); c.querySelector(".toggle").classList.toggle("on", on[i]); });
    var n = on.filter(Boolean).length, profit = on[1] ? 1 : 5;
    document.getElementById("bProfit").style.width = (profit / 5 * 100) + "%";
    document.getElementById("vProfit").textContent = "$" + profit;
    document.getElementById("bProd").style.width = "100%";
    document.getElementById("vProd").textContent = "same";
    document.getElementById("bCeau").style.width = (n / 4 * 100) + "%";
    document.getElementById("vCeau").textContent = n + " / 4";
    var m;
    if (n === 0) m = "Copied the AI. The submitted $25 looks exactly like everyone else's, and the learner believes they made $5. Nothing here supports an inference of judgment: the AI did the reasoning (P2).";
    else if (!on[1] && on[3]) m = "Mixed picture. The learner priced a new product later, but never noticed the missing $4 in this task. Check whether the later task even involved transport before crediting transfer (P7, P8).";
    else if (!on[1]) m = "Some process evidence, but the missing $4 went unnoticed, so the learner still claims $5. Setting up the task is the cheapest stage when AI is involved (the \\u201c20\\u201d of 20/80).";
    else if (!on[3]) m = "Caught the missing transport cost: real evidence of judgment in the moment (Evaluate)" + (on[2] ? ", backed by a justified price comparison (Analyze)" : "") + ". Still no sign the judgment lasts or transfers (P7).";
    else m = "The strongest case: the learner caught the error, " + (on[2] ? "justified the price, " : "") + "and two weeks later priced tomatoes without AI, explaining the transport effect. That is evidence the judgment is theirs and lasts (P6, P7).";
    document.getElementById("readout").textContent = m + " Product-only grading can't tell any of these learners apart.";
    document.getElementById("channel").textContent = CH[setting.value];
  }
  cards.forEach(function (c, i) { c.addEventListener("click", function () { on[i] = !on[i]; render(); }); });
  setting.addEventListener("change", render);
  document.querySelectorAll(".presets .chip").forEach(function (b) {
    b.addEventListener("click", function () { on = PRE[b.dataset.preset].map(Boolean); render(); });
  });
  render();
""" + lines(2092, 2156).replace(
    'var catNames = { data: "Data & returns", risk: "Risk & volatility", dist: "Distributions", model: "The models", fit: "Fitting", test: "Testing" };',
    'var catNames = ' + json.dumps({k: v[0] for k, v in GLOSS.items()}, ensure_ascii=False) + ';') + "\n</script>"
assert 'catNames = {"theory"' in script1 and script1.rstrip().endswith('})();\n</script>')

quiz = ("<script>\n(function () {\n  // ---------- Mini-quiz bank: a = index of the right option ----------\n  var Q = " + qjs + ";\n" +
        lines(2318, 2378) + """

  function hbars(id, rows, max, ref, refLabel) {
    var box = document.getElementById(id); if (!box) return;
    rows.forEach(function (r) {
      var d = document.createElement("div"); d.className = "hrow";
      d.innerHTML = '<span class="hlab">' + r[0] + '</span><div class="htrack">' + (ref ? '<i class="href" style="left:' + (ref / max * 100) + '%"></i>' : "") +
        '<i class="hfill ' + r[2] + '" style="width:' + (r[1] / max * 100) + '%"></i></div><span class="hval">' + r[3] + '</span>';
      box.appendChild(d);
    });
    if (refLabel) { var n = document.createElement("p"); n.className = "hnote"; n.textContent = refLabel; box.appendChild(n); }
  }
  hbars("ratioBars", [["Create/Scaffold", 20, "o", "~20%"], ["Evaluate · Analyze · Understand & Refine", 80, "r", "~80%"]], 100, 0, "The drafts' proposed emphasis. A heuristic, not a measurement.");
  hbars("srcBars", [["Numbered entries (Appendix B)", 41, "mut", "41"], ["Main reference list entries", 40, "o", "40"], ["Distinct candidate works retained", 36, "r", "36"]], 45);
})();
</script>""")
assert 'tally();' in quiz

fold = lines(2549, 2620).replace('var KEY = "guide-open-v1"', 'var KEY = "ceau-guide-open-v1"')
assert 'ceau-guide-open-v1' in fold and fold.strip().startswith('<script>') and fold.strip().endswith('</script>')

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

open(OUT, 'w').write(head + body + "\n" + script1 + "\n" + quiz + "\n" + fold + "\n</body>\n</html>\n")
print('wrote', OUT, sum(len(v) for v in Q.values()), 'quiz items,', sum(len(v[1]) for v in GLOSS.values()), 'terms,', len(QA), 'Q&A')
