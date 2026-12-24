"""Build docs/index.html, the plain-language summary, from the result files."""
import json
from collections import Counter
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
spec = pd.read_csv(HERE.parent / "analysis" / "results" / "specifications.csv")

REPO = "https://github.com/cbmca/open-data-falls"
STUDY_2011 = "https://pmc.ncbi.nlm.nih.gov/articles/PMC3042508/"
HOME_DATA = "https://physionet.org/content/ltmm/1.0.0/"
FOLLOW_DATA = "https://pmc.ncbi.nlm.nih.gov/articles/PMC5944953/"
CHANCE = 0.243  # 95th percentile of the most extreme |AUC - 0.5| under shuffled labels (summary.txt)

CHOICES = [
    ("direction", "Which sway?", [("ml", "Side to side"), ("ap", "Forward–back"), ("v", "Up–down")]),
    ("signal", "Which signal?", [("velocity", "Velocity"), ("acceleration", "Acceleration")]),
    ("fit", "Over what time?", [("short_0_1", "1 stride"), ("short_0_05", "½ stride"),
                                ("long_4_10", "Strides 4–10"), ("long_2_6", "Strides 2–6")]),
    ("strides", "How much walking?", [("50", "50 strides"), ("30", "30 strides")]),
    ("dim", "Model size?", [("5", "5"), ("7", "7")]),
    ("delay", "Time step?", [("ami", "Fitted to data"), ("fixed", "Fixed")]),
]
START = {"direction": "ml", "signal": "velocity", "fit": "long_4_10", "strides": "50", "dim": "5", "delay": "ami"}


def x(score, lo=25, hi=75):
    return 20 + (score - lo) / (hi - lo) * 720


def dot_chart():
    stack, dots = Counter(), []
    for r in spec.sort_values("auc").to_dict("records"):
        score = int(r["auc"] * 100 + 0.5)
        stack[score] += 1
        key = "|".join(str(r[k]) for k, _, _ in CHOICES)
        dots.append(f'<circle class="dot" data-k="{key}" data-s="{score}" data-d="{r["direction"]}" '
                    f'cx="{x(score):.1f}" cy="{262 - stack[score] * 11}" r="5"><title>Score {score}</title></circle>')
    assert max(stack.values()) <= 21, "tallest column would leave the chart"
    ticks = "".join(f'<text x="{x(t):.0f}" y="284" text-anchor="middle">{t}</text>' for t in (30, 40, 50, 60, 70))
    lo, hi = x(50 - CHANCE * 100), x(50 + CHANCE * 100)
    return (f'<svg viewBox="0 0 760 310" role="img" aria-label="Scores of all 192 analysis settings, '
            f'between {spec.auc.min() * 100:.0f} and {spec.auc.max() * 100:.0f}, all within the range luck can produce">'
            f'<rect x="{lo:.1f}" y="16" width="{hi - lo:.1f}" height="248" class="luck"/>'
            f'<text x="{lo + 8:.1f}" y="32">shaded: within reach of luck</text>'
            f'<line x1="{x(50):.0f}" x2="{x(50):.0f}" y1="44" y2="264" class="coin"/>'
            f'<text x="{x(50):.0f}" y="40" text-anchor="middle" class="lab">coin flip</text>'
            f'<line x1="20" x2="740" y1="264" y2="264" class="base"/>{ticks}{"".join(dots)}'
            f'<text x="380" y="304" text-anchor="middle">score out of 100</text></svg>')


def interval_chart(rows, label):
    out, height = [], 40 + len(rows) * 46
    for t in (30, 40, 50, 60, 70, 80):
        px = 250 + (t - 30) / 55 * 480
        out.append(f'<line x1="{px:.0f}" x2="{px:.0f}" y1="6" y2="{height - 30}" class="{"coin" if t == 50 else "grid"}"/>'
                   f'<text x="{px:.0f}" y="{height - 10}" text-anchor="middle">{t}</text>')
    for i, (name, score, lo, hi) in enumerate(rows):
        y = 28 + i * 46
        a, b, c = (250 + (v - 30) / 55 * 480 for v in (lo, score, hi))
        out.append(f'<text x="236" y="{y + 4}" text-anchor="end" class="lab">{name}</text>'
                   f'<line x1="{a:.0f}" x2="{c:.0f}" y1="{y}" y2="{y}" class="ci"/>'
                   f'<circle cx="{b:.0f}" cy="{y}" r="7" class="dot"><title>Score {score}, likely range {lo} to {hi}</title></circle>'
                   f'<text x="{b:.0f}" y="{y - 12}" text-anchor="middle" class="lab">{score}</text>')
    return f'<svg viewBox="0 0 760 {height}" role="img" aria-label="{label}">{"".join(out)}</svg>'


def bars(rows):
    return '<ul class="bars">' + "".join(
        f'<li class="{cls}"><span>{name}</span><i><b style="width:{(score - 50) * 4}%"></b></i><em>{score}</em></li>'
        for name, score, cls in rows) + "</ul>"


def controls():
    out = []
    for key, question, options in CHOICES:
        buttons = "".join(f'<button type="button" data-c="{key}" data-v="{v}" aria-pressed="{str(START[key] == v).lower()}">{t}</button>'
                          for v, t in options)
        out.append(f'<fieldset><legend>{question}</legend>{buttons}</fieldset>')
    return "".join(out)


CSS = """
:root{--bg:#0A0C10;--surface:#11151D;--border:rgba(255,255,255,.1);--text:#E7ECF3;--muted:#9AA4B5;--blue:#3987e5;--hi:#f2b33d;--teal:#2DD4BF;
--mono:"JetBrains Mono",ui-monospace,Menlo,monospace}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--bg);color:var(--text);font:17px/1.65 Inter,-apple-system,"Segoe UI",sans-serif}
a{color:var(--teal)}
header,section,footer{max-width:820px;margin:0 auto;padding:0 22px}
nav{padding:22px 0;font:13px var(--mono)}
header h1{font-size:clamp(36px,7vw,64px);line-height:1.08;letter-spacing:-.02em;margin:48px 0 20px}
header h1 span{color:var(--teal)}
.lede{font-size:20px;color:var(--muted);max-width:620px}
.tag{display:inline-block;margin-top:22px;font:12px var(--mono);color:var(--muted);border:1px solid var(--border);border-radius:99px;padding:5px 12px}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin-top:40px}
.card{background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:18px 20px}
.stats b{display:block;font-size:40px;line-height:1.1;color:var(--blue)}
.stats span,.card p{font-size:14px;color:var(--muted)}
section{margin-top:88px}
.kicker{font:12px var(--mono);letter-spacing:.14em;text-transform:uppercase;color:var(--teal)}
h2{font-size:clamp(24px,4vw,32px);line-height:1.2;margin:8px 0 14px}
h3{font-size:16px;margin-bottom:4px}
p+p{margin-top:12px}
figure{margin-top:24px}
figcaption{font-size:14px;color:var(--muted);margin-top:8px}
svg{width:100%;height:auto;display:block;font:13px Inter,sans-serif;fill:var(--muted)}
svg .lab{fill:var(--text)}
.dot{fill:var(--blue);stroke:var(--bg);stroke-width:1.5;transition:opacity .2s}
.dot.dim{opacity:.4}.dot.pick{fill:var(--hi);stroke:#fff;opacity:1}
.luck{fill:rgba(255,255,255,.05)}.coin{stroke:var(--muted);stroke-dasharray:4 4}
.grid,.base{stroke:var(--border)}.ci{stroke:var(--blue);stroke-width:3;stroke-linecap:round}
.walk{fill:none;stroke-width:3;stroke-linecap:round}
.picker{margin-top:22px}
fieldset{border:0;display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin-bottom:8px}
legend{float:left;width:160px;font-size:14px;color:var(--muted)}
button{font:13px Inter,sans-serif;color:var(--text);background:transparent;border:1px solid var(--border);border-radius:99px;padding:5px 12px;cursor:pointer}
button[aria-pressed=true]{background:var(--hi);border-color:var(--hi);color:#161000;font-weight:600}
.readout{margin-top:16px;display:flex;gap:18px;align-items:center}
.readout b{font-size:54px;color:var(--hi);min-width:80px;line-height:1}
.bars{list-style:none;margin-top:22px}
.bars li{display:grid;grid-template-columns:220px 1fr 34px;gap:12px;align-items:center;padding:6px 0;font-size:14px}
.bars i{display:block;height:14px;border-left:1px dashed var(--muted)}
.bars i b{display:block;height:100%;background:var(--blue);border-radius:0 4px 4px 0}
.bars .ours b{background:var(--hi)}.bars em{font-style:normal;font-weight:600}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin-top:22px}
.btn{display:inline-block;text-decoration:none;border:1px solid var(--teal);border-radius:10px;padding:10px 18px;margin:8px 8px 0 0;font-size:15px}
footer{margin-top:88px;padding-bottom:60px;font-size:13px;color:var(--muted)}
@media(max-width:600px){legend{width:100%;margin-bottom:4px}.bars li{grid-template-columns:130px 1fr 30px}svg{font-size:19px}}
@media(prefers-reduced-motion:reduce){.dot{transition:none}}
"""

SCRIPT = """
const state = __START__;
const order = __ORDER__;
const dots = [...document.querySelectorAll('#settings .dot')];
function draw() {
  const key = order.map(k => state[k]).join('|');
  for (const d of dots) {
    const pick = d.dataset.k === key;
    d.classList.toggle('pick', pick);
    d.classList.toggle('dim', !pick && d.dataset.d !== state.direction);
    if (pick) {
      d.parentNode.appendChild(d);
      const s = Number(d.dataset.s);
      document.getElementById('score').textContent = s;
      document.getElementById('meaning').textContent =
        s > 52 ? 'Fallers tend to measure as less stable than non-fallers.'
        : s < 48 ? 'Fallers tend to measure as MORE stable than non-fallers: the opposite conclusion.'
        : 'Essentially a coin flip.';
    }
  }
}
document.querySelectorAll('button[data-c]').forEach(b => b.addEventListener('click', () => {
  state[b.dataset.c] = b.dataset.v;
  document.querySelectorAll(`button[data-c="${b.dataset.c}"]`).forEach(o => o.setAttribute('aria-pressed', o === b));
  draw();
}));
draw();
""".replace("__START__", json.dumps(START)).replace("__ORDER__", json.dumps([k for k, _, _ in CHOICES]))

low, high = spec.auc.min() * 100, spec.auc.max() * 100

PAGE = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Can the way you walk predict a fall? | Chris McAndrew</title>
<meta name="description" content="An open-data check on walking stability and falls: 192 ways to run one analysis, and why the answer kept changing.">
<meta property="og:title" content="Can the way you walk predict a fall?">
<meta property="og:description" content="Open data, an AI research assistant, and 192 ways to run one analysis.">
<meta property="og:type" content="article">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&family=JetBrains+Mono&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>
<header>
  <nav><a href="https://cbmca.github.io/portfolio/">← Portfolio</a></nav>
  <h1>Can the way you walk <span>predict a fall?</span></h1>
  <p class="lede">My sister studies balance. One of her papers left a question open: does wobblier walking actually lead to falls? I took public data and an AI research assistant to see how far that question could be pushed.</p>
  <span class="tag">Working draft · not peer reviewed · prepared with AI assistance</span>
  <div class="stats">
    <div class="card"><b>192</b><span>reasonable ways to run the same analysis on the same 69 people</span></div>
    <div class="card"><b>{low:.0f}–{high:.0f}</b><span>range of scores they produced, where 50 is a coin flip</span></div>
    <div class="card"><b>52</b><span>score of the best lead when tested on 131 different people</span></div>
  </div>
</header>

<section>
  <p class="kicker">The idea</p>
  <h2>A steady walker's small wobbles stay small</h2>
  <p>Take two moments in a walk that look almost identical, then watch what happens next. In a stable walk the two stay close. In a less stable one they drift apart quickly. Researchers turn that rate of drift into a number.</p>
  <figure>
    <svg viewBox="0 0 760 190" role="img" aria-label="Illustration: two pairs of traces, one staying close and one drifting apart">
      <text x="10" y="24" class="lab">Steadier</text>
      <path class="walk" stroke="#3987e5" d="M10 62 C90 20 150 100 230 60 S370 20 450 60 S590 100 750 56"/>
      <path class="walk" stroke="#9AA4B5" d="M10 68 C90 28 150 106 230 68 S370 30 450 70 S590 108 750 68"/>
      <text x="10" y="122" class="lab">Less steady</text>
      <path class="walk" stroke="#3987e5" d="M10 156 C90 114 150 194 230 154 S370 114 450 154 S590 194 750 150"/>
      <path class="walk" stroke="#9AA4B5" d="M10 162 C90 124 150 194 230 140 S370 150 450 184 S590 126 750 118"/>
    </svg>
    <figcaption>Illustration only, not data.</figcaption>
  </figure>
  <p>The <a href="{STUDY_2011}">2011 study</a> that started this used a laboratory treadmill that moved unpredictably under healthy young adults. Its authors noted that the link to real falls still needed testing.</p>
</section>

<section>
  <p class="kicker">Try it</p>
  <h2>You be the analyst</h2>
  <p>I used recordings of everyday life: <a href="{HOME_DATA}">three days of a sensor on the lower back</a>, from older adults at home. The <b>score</b> answers one question: if you pick one faller and one non-faller at random, how often in 100 does the faller measure as less stable? <b>50 is a coin flip.</b></p>
  <p>Every choice below is defensible. Change them and watch your result move.</p>
  <div class="picker">{controls()}</div>
  <div class="readout card" aria-live="polite"><b id="score">–</b><span id="meaning"></span></div>
  <figure id="settings">{dot_chart()}
    <figcaption>One dot per setting. Yellow is your choice; bright blue shares your sway direction. When the group labels are shuffled at random, trying all 192 settings still turns up scores as far out as the shaded edges. Nothing here goes beyond that.</figcaption>
  </figure>
</section>

<section>
  <p class="kicker">Second look</p>
  <h2>The best lead did not hold up</h2>
  <p>Side-to-side stability over several strides looked promising at home. I wrote down that prediction, then tested it on <a href="{FOLLOW_DATA}">a different group of 131 people</a> who were followed for a year.</p>
  <figure>{interval_chart([("At home (64 people)", 66, 51, 80), ("Followed for a year (131)", 52, 42, 62)],
                          "Planned test: score 66 at home, 52 in the follow-up group")}
    <figcaption>Dots are scores; lines show the likely range (95% confidence). A line that crosses 50 is compatible with a coin flip.</figcaption>
  </figure>
  <p>A shorter-range version of the measure did lean the same way twice. It is a hint worth testing, not a result to rely on.</p>
  <figure>{interval_chart([("At home (64 people)", 57, 42, 71), ("Followed for a year (131)", 62, 53, 72)],
                          "Short-range measure: score 57 at home, 62 in the follow-up group")}
    <figcaption>Side to side, measured over one stride. This was one of many measures examined.</figcaption>
  </figure>
</section>

<section>
  <p class="kicker">For comparison</p>
  <h2>A stopwatch did about as well</h2>
  <p>The same home-recording volunteers also did ordinary clinic tests. Here is how well each one told fallers and non-fallers apart.</p>
  {bars([("Timed stand-up-and-walk", 68, ""), ("Walking speed", 67, ""), ("Four-square stepping", 66, ""),
         ("Best stability setting*", 66, "ours"), ("Berg balance scale", 60, ""), ("Walking index", 60, "")])}
  <figcaption>Bars start at 50, the coin flip. Scores are shown in each test's expected direction (for example, slower walkers fell more). The clinic tests cover all 71 volunteers; the stability setting covers 64.<br>* Picked after trying many, so it flatters the measure.</figcaption>
</section>

<section>
  <p class="kicker">How it was done</p>
  <h2>Hours of work, with a person steering</h2>
  <div class="cols">
    <div class="card"><h3>The AI did</h3><p>Searched the research, wrote and ran the code, processed 21 GB of recordings and drafted the write-up.</p></div>
    <div class="card"><h3>I did</h3><p>Set the question, chose what to pursue and supplied background on the research.</p></div>
    <div class="card"><h3>It stumbled</h3><p>A first download came back empty, and it proposed a study that had already been done. Both were caught.</p></div>
  </div>
  <p style="margin-top:18px">I did not time this against doing it by hand. Speed also cuts both ways: trying 192 settings is now cheap, and so is reporting only the one you like.</p>
</section>

<section>
  <p class="kicker">What would help</p>
  <h2>More shared data, shared well</h2>
  <p>None of this needed a new volunteer. It needed labs that had already recorded people carefully and published what they recorded. That is worth more of, and a useful shared dataset says:</p>
  <div class="cols">
    <div class="card"><h3>What was measured</h3><p>Equipment and protocol, so new contributions can match.</p></div>
    <div class="card"><h3>How it is checked</h3><p>Quality rules, and how errors get reported and fixed.</p></div>
    <div class="card"><h3>Who agreed to what</h3><p>Consent for reuse, and how privacy is protected.</p></div>
    <div class="card"><h3>Who gets credit</h3><p>For contributors, with citable versions.</p></div>
  </div>
</section>

<section>
  <p class="kicker">Read more</p>
  <h2>Check my work</h2>
  <p>This does not show that walking stability can't predict falls. The groups were small, the setting differs from the original study, and stability measured <i>during</i> a disturbance could not be tested at all.</p>
  <p><a class="btn" href="paper.html">Full write-up and references</a><a class="btn" href="{REPO}">Code and results on GitHub</a></p>
</section>

<footer>
  <p>Disclosure: I am the sibling of Patricia M. Young, whose research is the starting point here. She is not an author of this work.</p>
  <p>Data: <a href="{HOME_DATA}">Long Term Movement Monitoring Database</a> (PhysioNet, ODC-By) and <a href="{FOLLOW_DATA}">Bizovska et al. 2018</a> (PLOS ONE, CC BY).</p>
</footer>
<script>{SCRIPT}</script>
</body>
</html>
"""

(HERE.parent / "docs" / "index.html").write_text(PAGE)
print("built", len(PAGE), "characters")
