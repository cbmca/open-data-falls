"""Build paper.html from the result files and refs.json."""
import html
import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "analysis" / "results"
refs = json.load(open(HERE / "refs.json"))
spec = pd.read_csv(RES / "specifications.csv")

PMC = "https://pmc.ncbi.nlm.nih.gov/articles/PMC{}/"
PUBMED = "https://pubmed.ncbi.nlm.nih.gov/{}/"
# Reference order = order of first citation: key, DOI, how much was read, free link, what the link opens.
ORDER = [
    ("mc10", "10.1016/j.jbiomech.2010.02.003", "F", PMC.format(2866814), "free full text"),
    ("mc11", "10.1016/j.jbiomech.2010.11.007", "F", PMC.format(3042508), "free full text"),
    ("mc12", "10.1016/j.jbiomech.2011.12.027", "F", PMC.format(3321251), "free full text"),
    ("ros", "10.1016/0167-2789(93)90009-P", "F", "https://physionet.org/files/lyapunov/1.0.0/RosensteinM93.pdf", "free author manuscript"),
    ("meh", "10.1016/j.gaitpost.2017.12.016", "A", PUBMED.format(29304432), "PubMed abstract"),
    ("toe", "10.1016/j.gaitpost.2012.05.016", "A", PUBMED.format(22748312), "PubMed abstract"),
    ("wei", "10.1177/1545968313491004", "A", PUBMED.format(23774124), "PubMed abstract"),
    ("ih15", "10.1155/2015/402596", "F", PMC.format(4605256), "free full text"),
    ("ih16", "10.1016/j.jbiomech.2016.03.019", "A", PUBMED.format(27040389), "PubMed abstract"),
    ("vs", "10.1371/journal.pone.0158623", "F", PMC.format(4936679), "free full text"),
    ("zha", "10.1016/j.jamda.2024.105107", "S", "https://www.biorxiv.org/content/10.1101/2022.09.26.509506v1.full", "free preprint"),
    ("biz", "10.1371/journal.pone.0197091", "P", PMC.format(5944953), "free full text"),
    ("yang", "10.1016/j.jbiomech.2014.10.006", "F", PMC.format(4469383), "free full text"),
    ("qiao", "10.1016/j.gaitpost.2018.03.011", "F", PMC.format(6266865), "free full text"),
    ("sin", "10.1016/j.jbiomech.2012.05.039", "F", PMC.format(9128720), "free full text"),
    ("pn", "10.1038/s44360-026-00096-z", "F", PMC.format(13641116), "free full text"),
]
NUM = {key: i + 1 for i, (key, *_) in enumerate(ORDER)}


def c(*keys):
    return "[" + ", ".join(f'<a href="#r{NUM[k]}">{NUM[k]}</a>' for k in keys) + "]"


def reference_list():
    mark = {"F": "†", "P": "¶", "A": "‡", "S": "§"}
    items = []
    for key, doi, read, url, kind in ORDER:
        r = refs[doi]
        names = [n.replace("Sinitksi", "Sinitski") for n in r["authors"]]
        authors = ", ".join(names[:6]) + (", et al." if len(names) > 6 else "")
        title = html.unescape(r["title"]).rstrip(".")
        journal = html.unescape(r["journal"])
        vol = f' {r["volume"]}' if r["volume"] else ""
        page = f':{r["page"]}' if r["page"] else ""
        items.append(f'<li id="r{NUM[key]}">{html.escape(authors)} ({r["year"]}). {html.escape(title)}. '
                     f'<i>{html.escape(journal)}</i>{vol}{page}. <a href="{url}"><b>{kind}</b></a> · doi:{doi} '
                     f'<span class="mark">{mark[read]}</span></li>')
    return "<ol>" + "".join(items) + "</ol>"


def axis(x, y0, y1, ticks):
    out = []
    for t in ticks:
        out.append(f'<line x1="{x(t):.1f}" x2="{x(t):.1f}" y1="{y0}" y2="{y1}" class="{"ref" if t == 0.5 else "grid"}"/>'
                   f'<text x="{x(t):.1f}" y="{y1 + 16}" text-anchor="middle">{t:.1f}</text>')
    return "".join(out)


def figure_settings():
    x = lambda v: 150 + (v - 0.3) / 0.5 * 500
    out = [axis(x, 10, 232, [0.3, 0.4, 0.5, 0.6, 0.7, 0.8])]
    for row, (key, label) in enumerate([("ml", "Side to side"), ("ap", "Forward–back"), ("v", "Vertical")]):
        mid = 45 + row * 74
        out.append(f'<text x="138" y="{mid + 4}" text-anchor="end" class="lab">{label}</text>')
        d = spec[spec.direction == key].sort_values("auc").reset_index(drop=True)
        for i, r in d.iterrows():
            cy = mid + ((i * 7) % 13 - 6) * 3.6  # spread overlapping dots; vertical position has no meaning
            tip = f"AUC {r.auc:.3f} | {r.fit}, {r.signal}, dim {r['dim']}, delay {r.delay}, {r.strides} strides"
            out.append(f'<circle cx="{x(r.auc):.1f}" cy="{cy:.1f}" r="3.5" class="dot"><title>{tip}</title></circle>')
    out.append('<text x="400" y="268" text-anchor="middle" class="lab">AUC (0.5 = no separation; above 0.5 = larger in fallers)</text>')
    return f'<svg viewBox="0 0 680 276" role="img" aria-label="AUC of all 192 analysis settings by movement direction">{"".join(out)}</svg>'


FOLLOW = [("Long-term, side to side (planned test)", (0.520, 0.42, 0.62), (0.436, 0.28, 0.60)),
          ("Long-term, vertical", (0.442, 0.35, 0.54), (0.402, 0.26, 0.55)),
          ("Long-term, forward–back", (0.500, 0.40, 0.60), (0.484, 0.33, 0.64)),
          ("Short-term, side to side", (0.624, 0.53, 0.72), (0.673, 0.52, 0.82)),
          ("Short-term, vertical", (0.522, 0.42, 0.63), (0.482, 0.31, 0.66)),
          ("Short-term, forward–back", (0.596, 0.49, 0.70), (0.635, 0.47, 0.78))]


def figure_followup():
    x = lambda v: 250 + (v - 0.2) / 0.7 * 400
    out = [axis(x, 10, 232, [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9])]
    for i, (label, (a, lo, hi), _) in enumerate(FOLLOW):
        y = 30 + i * 36
        out.append(f'<text x="236" y="{y + 4}" text-anchor="end" class="lab">{label}</text>'
                   f'<line x1="{x(lo):.1f}" x2="{x(hi):.1f}" y1="{y}" y2="{y}" class="ci"/>'
                   f'<circle cx="{x(a):.1f}" cy="{y}" r="5" class="dot"><title>AUC {a:.3f} (95% CI {lo:.2f}–{hi:.2f})</title></circle>')
    out.append('<text x="450" y="268" text-anchor="middle" class="lab">AUC, one or more falls in the following year vs none (95% CI)</text>')
    return f'<svg viewBox="0 0 680 276" role="img" aria-label="Follow-up results for six trunk stability measures">{"".join(out)}</svg>'


def table(head, rows):
    return ('<div class="scroll"><table><thead><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(f"<td>{v}</td>" for v in r) + "</tr>" for r in rows) + "</tbody></table></div>")


t_reference = table(["Window", "Direction", "AUC (95% CI)", "p", "p × 6"], [
    ["Short (0–1 stride)", "Side to side", "0.57 (0.42–0.71)", "0.36", "1.00"],
    ["Short (0–1 stride)", "Forward–back", "0.65 (0.50–0.78)", "0.048", "0.29"],
    ["Short (0–1 stride)", "Vertical", "0.54 (0.39–0.69)", "0.59", "1.00"],
    ["Long (4–10 strides)", "Side to side", "0.66 (0.51–0.80)", "0.035", "0.21"],
    ["Long (4–10 strides)", "Forward–back", "0.47 (0.32–0.62)", "0.67", "1.00"],
    ["Long (4–10 strides)", "Vertical", "0.48 (0.34–0.63)", "0.79", "1.00"]])

t_choices = table(["Analysis choice", "Levels", "Mean change in AUC"], [
    ["Movement direction", "vertical, side to side, forward–back", "0.14"],
    ["Signal", "velocity, acceleration", "0.08"], ["Segment length", "30, 50 strides", "0.07"],
    ["Time delay", "mutual information, fixed 0.1 stride", "0.07"], ["Embedding dimension", "5, 7", "0.05"],
    ["Fit window (within short or long)", "0–0.5 / 0–1; 2–6 / 4–10 strides", "0.03"]])

t_clinical = table(["Measure", "Home-recording group (AUC)", "Follow-up group, 1+ falls", "Follow-up group, 2+ falls"], [
    ["Timed Up and Go", "0.68", "–", "–"], ["Four Square Step Test", "0.66", "–", "–"],
    ["Walking speed", "0.33", "0.47", "0.40"], ["Berg Balance Scale", "0.40", "–", "–"],
    ["Dynamic Gait Index", "0.40", "–", "–"], ["Tinetti total", "–", "0.42", "0.24"], ["Age", "0.48", "–", "–"]])

t_follow = table(["Trunk measure", "1+ falls: AUC (95% CI)", "2+ falls: AUC (95% CI)"],
                 [[l, f"{a[0]:.2f} ({a[1]:.2f}–{a[2]:.2f})", f"{b[0]:.2f} ({b[1]:.2f}–{b[2]:.2f})"] for l, a, b in FOLLOW])

CSS = """
body{background:#fff;color:#1a1a1a;font:17px/1.6 Charter,Georgia,serif;margin:0}
main{max-width:720px;margin:0 auto;padding:40px 20px 80px}
h1{font-size:28px;line-height:1.25;text-align:center;margin:24px 0 8px}
h2{font-size:20px;margin:36px 0 8px}h3{font-size:17px;margin:22px 0 4px}
.draft{font:13px/1.5 system-ui,sans-serif;border:1px solid #999;padding:8px 12px;text-align:center}
.authors{text-align:center;color:#555}
.abstract{margin:24px 0;padding:4px 24px;border-top:1px solid #ccc;border-bottom:1px solid #ccc;font-size:16px}
a{color:#1c5cab}blockquote{margin:12px 24px;font-style:italic}
table{border-collapse:collapse;width:100%;font:14px/1.45 system-ui,sans-serif}
th,td{border-bottom:1px solid #ddd;padding:5px 8px;text-align:left}th{border-bottom:2px solid #555}
.scroll{overflow-x:auto}figure{margin:24px 0}figcaption,.cap{font-size:14px;color:#444}
svg{width:100%;height:auto;font:12px system-ui,sans-serif;fill:#555}
svg .lab{fill:#222}.grid{stroke:#e3e3e3}.ref{stroke:#555;stroke-dasharray:4 3}
.dot{fill:#2a78d6;stroke:#fff;stroke-width:1}.ci{stroke:#2a78d6;stroke-width:2}
ol li{font-size:14px;margin-bottom:6px;overflow-wrap:anywhere}.mark{color:#777}
@media print{.draft{border-color:#000}main{padding:0}}
"""

body = f"""
<p class="draft"><b>WORKING DRAFT. Not peer reviewed. Not submitted.</b> Prepared with AI assistance.</p>
<h1>Open Data, New Questions: What AI-Assisted Research Could, and Couldn’t, Tell Us About Balance and Falls</h1>
<p class="authors">Chris McAndrew</p>

<section class="abstract"><h2>Abstract</h2>
<p>How much can you learn from research data that others have already collected and shared? We put that question to a problem that matters to many families: can the way an older person walks reveal their risk of falling?</p>
<p>Our starting point was the biomechanics research of Patricia M. Young and colleagues, including a 2011 study that left the link between walking instability and real falls for future work. The original recordings are not public as far as we found, so we could not rerun it. Instead, we applied one of its stability measures to home-walking recordings from 69 older adults, using 192 combinations of analysis settings. The answer shifted with the settings, and none clearly beat chance. One promising lead then failed to hold up in a separate group of 131 people followed for a year. A weaker short-term signal leaned the same way in both groups, but not strongly enough to rely on. Simple clinical tests did as well or better in most comparisons.</p>
<p>For biomechanics and biomedical research, the lesson reaches beyond falls: a finding can depend heavily on choices buried in the analysis. Shared data and code let others see those choices, test them and build on the work.</p>
<p>The surprise was the pace. With an AI research and analysis assistant, we went from a researcher’s name to a literature review, working code, a 21 GB analysis and a follow-up test in a matter of hours. People still steered the questions and supplied key facts, and the work had stumbles, including a proposed study that turned out to have been done already.</p>
<p>We believe this strengthens the case for academic labs to gather reliable data at scale and open it for collaboration. That raises the bar for the labs: their data must be as relevant and accurate as possible, with clear guidelines on how others contribute, how quality is checked, how participants are protected and who gets credit.</p>
<p>AI can lower the cost of asking new questions, but it cannot supply evidence that was never collected. Whether stability measured <i>during</i> a disturbance predicts falls still needs new data, ideally designed from the start to be shared.</p></section>

<h2>1. Introduction</h2>
<p>Young (publishing as McAndrew and McAndrew Young) and colleagues studied how people stay stable while walking when the floor or the visual scene is moved unpredictably {c("mc10", "mc11", "mc12")}. The 2011 study measured how fast small differences in trunk motion grow from stride to stride (the local divergence exponent, estimated after Rosenstein et al. {c("ros")}) in 12 healthy young adults {c("mc11")}. Its authors wrote:</p>
<blockquote>“While we do presume that decreased stability leads to increased risk of falling, we did not test that directly in this study, since we did not apply perturbation large enough to induce falls. The direct connections to actual falls should be explored in future research.”</blockquote>
<p>We asked how far that question can be pursued with openly available data, and how much AI assistance changes the cost of trying.</p>

<h2>2. Prior work</h2>
<p>Later studies have examined the question in several ways. Reported values of the exponent vary widely between laboratories because methods differ {c("meh")}. Short-term instability and gait variability were associated with past falls in 134 adults aged 50–75 {c("toe")}. Daily-life gait measures improved identification of fallers in the home-recording data we use here {c("wei")}; on the same data, a phase-dependent variant separated groups well, with larger values in <i>non</i>-fallers {c("ih15")}, and the choice of algorithm changed AUC from 0.59 to 0.75 {c("ih16")}. In 319 older people followed prospectively, cross-validated models combining daily-life gait quality with fall history and other factors reached AUC 0.66–0.76 {c("vs")}, but a preprint testing three published daily-life models in a new cohort of 263 found moderate to near-chance accuracy, with the gait-only model near chance {c("zha")}. In 131 older adults, one side-to-side stability measure was weak on its own for predicting multiple falls, though its authors judged it useful alongside a clinical score {c("biz")}. In 187 older adults, local and orbital stability from a short stretch of ordinary walking did not predict who fell after an induced slip {c("yang")}. In a small study of older fallers, the response to a visual perturbation appeared independent of baseline stability, suggesting it has to be measured directly {c("qiao")}. The 2011 study also asked how the response scales with perturbation size; a follow-up in healthy adults found the type of perturbation mattered far more than its size {c("sin")}.</p>
<p>Our analysis therefore does not claim to be the first test of stability against falls. It asks how sensitive the answer is to analysis choices. This review was targeted, not systematic.</p>

<h2>3. Methods</h2>
<h3>3.1 Data</h3>
<p><b>Home recordings.</b> The Long Term Movement Monitoring database on PhysioNet {c("wei", "pn")}: three days of lower-back acceleration at 100 Hz from 71 community-living older adults (40 non-fallers and 31 fallers, defined as two or more self-reported falls in the past year). Open Data Commons Attribution License. All 294 checksummed files verified.</p>
<p><b>Follow-up group.</b> The supporting data of Bizovska et al. {c("biz")}: 131 adults aged 60 and over, stability computed by those authors from five minutes of corridor walking with a trunk sensor near the fifth lumbar vertebra, falls recorded for one year.</p>
<h3>3.2 Finding walking and computing stability</h3>
<p>Walking was detected in 10-second windows (vertical acceleration standard deviation above 0.1 g and a step-rhythm autocorrelation peak above 0.4 at 0.35–0.8 s). Up to 30 segments per person, one per walking bout, were resampled to 100 points per stride. Velocity was obtained by integrating acceleration with a 0.2 Hz high-pass filter. Each person’s value was the median across segments; at least five segments were required. Two people, both fallers, did not meet this in any setting.</p>
<p>The code was checked against signals with known answers: it returned 0.885 for the Lorenz system (textbook value about 0.906) and zero for a periodic signal. The walking detector was <i>not</i> validated against labelled recordings.</p>
<h3>3.3 Analysis plan</h3>
<p>The plan was written before any comparison between groups. The setting closest to the 2011 study was velocity, embedding dimension 5, delay from average mutual information, and fit windows of 0–1 and 4–10 strides, here with 50-stride segments. We then varied direction, signal, dimension, delay, segment length and fit window, giving 192 settings. Group separation is reported as AUC, the probability that a randomly chosen faller has a larger value than a randomly chosen non-faller. To allow for picking the best of many settings, the most extreme observed AUC was compared with the most extreme AUC across the same settings in 2,000 random relabellings.</p>
<p>For the follow-up group, the primary test (long-term, side-to-side exponent higher in people with one or more falls) was recorded before the data were opened. The source was changed to the journal’s supporting file, and the sensor to the trunk, before computing. We had already seen the authors’ published summary that side-to-side stability helped predict falls. Intervals are from 4,000 bootstrap samples; p values from Mann–Whitney tests.</p>
<h3>3.4 Use of AI</h3>
<p>An AI assistant (Claude, Anthropic, used through Claude Code) searched the literature, wrote and ran the analysis code, and drafted this text. People set the questions, chose which analyses to pursue, and supplied background on the researcher. Errors along the way included a first download that returned only empty files and a recommended study that had already been done; both were caught and corrected.</p>

<h2>4. Results</h2>
<h3>4.1 The answer depends on the settings</h3>
<p>Across 192 settings, AUC ranged from 0.37 to 0.66 (median 0.53); after removing the effects of age and stride time, 0.39 to 0.69. The most extreme setting was no more extreme than chance relabelling produces (corrected p = 0.77). Movement direction changed results most (Table 1, Figure 1).</p>
<p class="cap"><b>Table 1.</b> Influence of each choice: average change in AUC when that choice alone changes.</p>{t_choices}
<figure>{figure_settings()}<figcaption><b>Figure 1.</b> Each dot is one of 192 analysis settings. Hover for its details. Dots are offset vertically only to reduce overlap.</figcaption></figure>
<p>In the settings closest to the 2011 study, long-term side-to-side stability gave the largest separation (Table 2). The uncorrected result did not survive correction for the six tests; the intervals and correction were added after the plan.</p>
<p class="cap"><b>Table 2.</b> Reference settings (64 people, 26 fallers).</p>{t_reference}
<p>Stride-time variability (AUC 0.48) and short-term stability in one-minute supervised walks (median 0.49) showed no separation.</p>
<h3>4.2 The lead did not carry over</h3>
<p>In the follow-up group (81 with no falls, 35 with one, 15 with two or more), the planned test was not confirmed: AUC 0.52 (95% CI 0.42–0.62, p = 0.70). Short-term side-to-side stability separated the groups somewhat (0.62; 0.67 for two or more falls), but it was one of twelve stability measures examined and would not survive correction. The 0.67 matches the authors’ published value and is not a new finding {c("biz")}.</p>
<figure>{figure_followup()}<figcaption><b>Figure 2.</b> Trunk stability measures in the follow-up group.</figcaption></figure>
<p class="cap"><b>Table 3.</b> The same results, including the stricter fall definition.</p>{t_follow}
<h3>4.3 Comparison with simple tests</h3>
<p class="cap"><b>Table 4.</b> Clinical measures. Values below 0.5 mean fallers scored lower; 0.24 separates as well as 0.76.</p>{t_clinical}
<p>Simple measures did as well or better in most comparisons. The exception was one or more falls in the follow-up group, where short-term side-to-side stability (0.62) separated slightly more than the Tinetti score (0.42, equivalent to 0.58). No formal test compared them.</p>

<h2>5. Discussion</h2>
<h3>5.1 What the findings mean</h3>
<p>We did not find a stability measure that reliably identified fallers. This is not evidence that none exists: the groups are small and the methods differ from the original study. It does show that a single well-chosen setting could have been reported as a positive finding, while a neighbouring one pointed the other way. Pre-stated analyses, reported alternatives and shared code make that visible.</p>
<h3>5.2 Open data as shared infrastructure</h3>
<p>We argue, from this one case, that academic labs should continue to gather reliable data at scale and open it for collaboration, concentrating on what outsiders cannot easily do: recruiting, measuring well and following participants. This places a heavier responsibility on the lab. We propose that a shared dataset state:</p>
<ul><li>what was collected, with which equipment and protocol, and what new contributions must match;</li>
<li>how quality is checked, and how errors are reported and corrected;</li>
<li>how participants’ consent covers sharing and reuse, and how privacy is protected;</li>
<li>how contributors are credited, and how versions are cited.</li></ul>
<h3>5.3 The pace of AI-assisted work</h3>
<p>The path from a researcher’s name to a tested follow-up took hours. We did not run a comparison against unassisted work, so we do not claim a measured speed-up. Faster analysis also makes it easier to try many settings until something looks significant, which strengthens the case for written plans and human review.</p>
<h3>5.4 What still needs new data</h3>
<p>Both open datasets recorded ordinary walking. Whether stability measured during a perturbation predicts future falls cannot be answered from them. We found no study that had done so with these measures, though our search was not exhaustive.</p>

<h2>6. Limitations</h2>
<p>We did not reproduce the original experiments. Sensor position, walking environment and signal processing differ from the 2011 study. Only one stability algorithm was used on the home recordings. Walking speed at home is unknown. Falls were self-reported, and retrospective in the home-recording group. Follow-up stability values were computed by others and could not be varied. Four cited studies were read only as abstracts, because no free full text was reachable, and one only as an automated summary of its preprint.</p>

<h2>Data and code availability</h2>
<p>Both datasets are public at the sources cited. Code, analysis plan and results: <a href="https://github.com/cbmca/open-data-falls">github.com/cbmca/open-data-falls</a>. The plan was written before group comparisons but was not registered with a time-stamped service.</p>
<h2>Ethics</h2>
<p>Secondary analysis of publicly released, de-identified data. No institutional review determination was sought.</p>
<h2>Competing interests and funding</h2>
<p>Chris McAndrew is the sibling of Patricia M. Young, whose research is the starting point of this work. She is not an author of it. This was a self-directed project with no external funding.</p>

<h2>References</h2>
<p class="cap">Links go to a free copy where one was found. Reading status: † full text; ¶ full text and supporting data; ‡ abstract only; § preprint, read as an automated summary; the published version was not read.</p>
{reference_list()}
"""

(HERE.parent / "docs" / "paper.html").write_text(
    '<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
    f"<title>Open Data, New Questions (draft)</title><style>{CSS}</style></head><body><main>{body}</main></body></html>")
print("built", (HERE.parent / "docs" / "paper.html").stat().st_size, "bytes")
