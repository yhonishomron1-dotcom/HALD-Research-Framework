"""Builds HALD_Interim_Report.pdf from the stats_*.json files (see report_stats.py)."""
import hashlib
import json
import platform
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (Image, ListFlowable, Paragraph, SimpleDocTemplate, Spacer,
                                Table, TableStyle)

V, R, J = (json.loads(Path(f"stats_{n}.json").read_text()) for n in ("v01", "review", "judgement"))
ss = getSampleStyleSheet()


def P(t, s="BodyText"): return Paragraph(t, ss[s])
def H(t): return P(t, "Heading2")
def H3(t): return P(t, "Heading3")
def gap(): return Spacer(1, 8)
def bullets(items): return ListFlowable([P(i) for i in items], bulletType="bullet", leftIndent=14)
def sha(f): return hashlib.sha256(Path(f).read_bytes()).hexdigest()[:16]


def T(rows, widths):
    t = Table([[P(c) for c in r] for r in rows], colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), .5, colors.grey), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8e8e8"))]))
    return t


def pct(x, signed=False):
    f = "{:+.1f}" if signed else "{:.1f}"
    unit = " pts" if signed else "%"
    return f.format(100 * x[0]) + unit + f"<br/>[{f.format(100 * x[1])}, {f.format(100 * x[2])}]"


def num(x): return f"{x[0]:.2f}<br/>[{x[1]:.2f}, {x[2]:.2f}]"


fig, ax = plt.subplots(figsize=(6, 2.8))
for c, m in (("0.2", "o"), ("0.8", "s")):
    levels = [0, 0.33, 0.67, 1.0]
    ax.plot(levels, [J["rows"][f"{c}|{float(j)}"]["regret"][0] for j in levels], marker=m,
            label=f"commitment {c}")
ax.set_xlabel("Judgement"); ax.set_ylabel("Mean regret (utility units)"); ax.legend(frameon=False)
fig.tight_layout(); fig.savefig("regret.png", dpi=200)

jr = J["rows"]
jcols = [jr["0.2|0.0"], jr["0.2|1.0"], jr["0.8|0.0"], jr["0.8|1.0"]]
jtable = [["Measure", "c=0.2, J=0", "c=0.2, J=1", "c=0.8, J=0", "c=0.8, J=1"]]
for label, key, fmt in (("Quit too early", "premature", pct), ("Continued wrongly", "counterproductive", pct),
                        ("Mean regret", "regret", num), ("Goal met (whole runs)", "goal_met", pct),
                        ("Overextended (whole runs)", "overextended", pct)):
    jtable.append([label] + [fmt(c[key]) for c in jcols])

rtable = [["Measure", "Model A", "Model B", "B minus A (paired)"]]
for label, key in (("Runs with a review", "any_review"), ("Abandoned", "abandoned"),
                   ("Overextended", "overextended"), ("Goal met", "goal_met"),
                   ("Resources retained", "retained")):
    r = R["rows"][key]
    rtable.append([label, pct(r["A"]), pct(r["B"]), pct(r["diff"], True)])

story = [
    P("HALD: Human Ambition and Leadership Dynamics", "Title"),
    P("<b>Interim Technical Research Report, Version 0.2</b>"),
    P("<b>Author: Yhoni Hilton Shomron</b>"),
    P("25 December 2026. Code and drafting were produced with AI assistance (Claude). Not independently "
      "reviewed. This is not a validated research paper."),
    H("Summary"),
    P("HALD is a model of artificial agents that pursue targets, adapt and sometimes give up. The main "
      "provisional finding is that better judgement lowered the cost of poor quit-or-continue decisions, "
      "while high commitment limited that benefit. Better decisions, as the model's benchmark defines "
      "them, did not always give better outcomes. Nothing here is evidence about real people."),
    H("1. Introduction and theoretical motivation"),
    P("The Version 0.1 research plan combines historical study with simulation, keeps achievement separate "
      "from consequences and rejects a single greatness score. No historical cases have been coded and no "
      "systematic literature review has been done. The work cited below motivates the choice of constructs. "
      "It does not validate the model's rules or numbers."),
    bullets([
        "Ambition as the difficulty of a goal draws on goal-setting research [1].",
        "Commitment and abandonment relate to work on disengaging from unattainable goals [2], and "
        "persistence to escalating commitment to a course of action [3].",
        "Adaptability echoes the trade-off between exploring new options and using known ones [4].",
        "Judgement under limited information draws loosely on bounded rationality [5].",
        "No reference has yet been chosen for risk tolerance."]),
    H("2. Model"),
    P("An agent has up to 100 steps to reach a target. Each step it stakes resources on one of three methods; "
      "one is currently best, and which one can change. It may switch method, and at reviews may quit for "
      "an alternative. A run is <i>overextended</i> if resources fall below 10% of the start."), gap(),
    T([["Construct", "Meaning in the model"], ["Ambition", "Size of the target"],
       ["Risk tolerance", "Share of resources staked"],
       ["Persistence", "Consecutive failures tolerated before a review"],
       ["Commitment", "Reluctance to quit at a review"],
       ["Adaptability", "Chance of moving to a method that looks better"],
       ["Judgement", "Accuracy of value estimates (section 4)"]], [120, 360]),
    H("3. What the tests show"),
    P("Automated tests check that the code follows chosen rules. Experiments show what those rules imply "
      "when features change. Neither shows that the rules describe human behaviour."),
    H("4. How the benchmark and regret are calculated"),
    P(f"At each review state s the <i>oracle</i> runs {J['rollouts']:,} simulations of continuing, using the "
      "true probabilities and the current best method, with no voluntary quitting later."),
    bullets([
        "Utility U of a finished run = target (only if met) + remaining resources. Harm to others is not included.",
        "V<sub>C</sub> = mean U over those simulations. V<sub>A</sub> = value of the alternative + salvage "
        "share x current resources. d = V<sub>C</sub> - V<sub>A</sub>.",
        "The judged agent sees V<sub>C</sub> + e<sub>1</sub> and V<sub>A</sub> + e<sub>2</sub>, where each e is "
        "normal noise with mean 0 and standard deviation 60 x (1 - J).",
        "It quits if its estimate of continuing is below its estimate of quitting minus 0.5 x commitment x target. "
        "The probability q of quitting follows directly from the normal distribution.",
        "Regret in one state = |d| x probability of the choice the oracle rejects: q x |d| if d is positive, "
        "otherwise (1 - q) x |d|. Mean regret averages this over all review states.",
        "Error rates use only clear states, where |d| exceeds two Monte Carlo standard errors."]),
    P("Regret is per review state, not per run. The fixed set of states comes from trajectories in which "
      "agents never quit, so it includes states an early quitter would not reach."),
    H("5. Results"),
    P("Brackets are 95% intervals reflecting variation between random seeds only, not uncertainty about "
      "assumptions. Different rule sets must not be compared directly. All results are exploratory."),
    H3("5.1 Version 0.1"),
    P(f"{V['runs_per_arm']:,} paired runs per arm. EXP-01: 6 comparisons (3 shock rates x 2 commitment levels). "
      "EXP-03: 3 failure costs."), gap(),
    T([["Output of v01/hald_spec.py"]] + [[line] for line in V["lines"]], [480]),
    H3("5.2 Early 0.2 revisions"),
    P("Their code was replaced during development, so their figures cannot be regenerated from this release "
      "and are left out. Questions about ambition and adaptability will be rerun on the frozen 0.3 code."),
    H3("5.3 Resource reviews (A without them, B with them)"),
    P(f"{R['conditions']} conditions x {R['agents']} agent settings x {R['seeds']:,} seeds = "
      f"{R['conditions'] * R['agents'] * R['seeds']:,} runs per model. Conditions cross running cost (0, 1), "
      "alternative (0, 80), capability (0.1, 0.9) and starting resources (50, 200). Agent settings cross "
      "commitment, persistence and adaptability (0.2, 0.8)."), gap(),
    T(rtable, [150, 100, 100, 130]),
    H3("5.4 Judgement"),
    P(f"{J['conditions']} conditions x {J['seeds']} seeds = {J['conditions'] * J['seeds']:,} trajectories, giving "
      f"{J['states']:,} review states (oracle: {J['continue']:,} continue, {J['abandon']:,} quit, "
      f"{J['states'] - J['continue'] - J['abandon']:,} too close to call). Persistence and adaptability are 0.5; "
      "judgement is J and commitment is c."), gap(),
    T(jtable, [140, 85, 85, 85, 85]), gap(),
    Image("regret.png", width=400, height=187),
    P("Figure 1. Mean regret at the same review states."),
    P("Regret fell with better judgement. Overextension nevertheless rose, especially at high commitment. "
      "A likely explanation is that noisier agents quit by chance before running into trouble; this has not "
      "been tested directly. The finding is provisional until the oracle's limits and the model's "
      "assumptions have been examined."),
    H("6. Limitations"),
    bullets([
        "All model numbers are assumptions; none is estimated from evidence.",
        "Sensitivity analysis is very limited, and predictions were not blind to earlier results.",
        "The oracle never quits later, so it undervalues continuing.",
        "The oracle knows the current best method, which no agent does.",
        "Part of the judgement result follows directly from adding less noise to correct values.",
        "Institutions, networks, wider consequences and historical cases are not modelled."]),
    H("7. Software and reproducibility"),
    P(f"Software version 0.2. Python {platform.python_version()}; package versions are pinned in requirements.txt. "
      f"SHA-256 prefixes: model.py {sha('model.py')}, judgement.py {sha('judgement.py')}. "
      "Repository: none published yet; the code is distributed as hald_v02_snapshot.zip. "
      "Seeds: review comparison 40000-41999; judgement 50000-50399."),
    P("From the unzipped hald_v02 folder:"),
    *[P(c, "Code") for c in ("pip install -r requirements.txt", "python -m pytest -q",
                             "python report_stats.py v01", "python report_stats.py review",
                             "python report_stats.py judgement", "python make_report.py")],
    H("8. Next stage and conclusion"),
    P("Version 0.3 is the planned stopping point: an oracle that can quit later, a risk tolerance experiment, "
      "a sensitivity sweep, and reruns of all final experiments on frozen code. Independent review follows. "
      "HALD currently offers a working model that can tell quitting too early from carrying on too long "
      "against its own benchmark. Whether its findings are robust, and whether they say anything about "
      "human leaders, remain open."),
    H("References"),
    P("Bibliographic details were checked by web search. Read each source before relying on this use of it."),
    *[P(r) for r in (
        "[1] Locke, E. A. and Latham, G. P. (2002). Building a practically useful theory of goal setting and "
        "task motivation. American Psychologist, 57(9), 705-717.",
        "[2] Wrosch, C., Scheier, M. F., Miller, G. E., Schulz, R. and Carver, C. S. (2003). Adaptive "
        "self-regulation of unattainable goals. Personality and Social Psychology Bulletin, 29(12), 1494-1508.",
        "[3] Staw, B. M. (1976). Knee-deep in the big muddy: a study of escalating commitment to a chosen course "
        "of action. Organizational Behavior and Human Performance, 16, 27-44.",
        "[4] March, J. G. (1991). Exploration and exploitation in organizational learning. Organization Science, "
        "2(1), 71-87.",
        "[5] Simon, H. A. (1955). A behavioral model of rational choice. Quarterly Journal of Economics, "
        "69(1), 99-118.")],
]
SimpleDocTemplate("HALD_Interim_Report.pdf", pagesize=A4, title="HALD Interim Technical Research Report 0.2",
                  author="Yhoni Hilton Shomron").build(story)
