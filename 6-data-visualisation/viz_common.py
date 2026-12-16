#!/usr/bin/env python3
"""Shared plotting helpers for the results figures (imported by rq1/rq1.py, rq3/rq3.py, rq2/rq2.py).

Counts are studies (a study counts once per value); every panel states how many of the
39 studies report the parameter.

Usage:
  python3 figures.py                 # bar figures (default) into ./output
  python3 figures.py --style donuts  # nested donuts with study counts, for comparison
  python3 figures.py --min-studies 2 # fold values reported by fewer studies into "Other"
"""
import os, sys, math, argparse, collections
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Wedge, Rectangle
from matplotlib.colors import to_rgb
from matplotlib.ticker import MaxNLocator

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "5-data-analysis"))
from slr_data import Data, N_STUDIES

N = N_STUDIES
# categorical slots (validated for colour-vision deficiency, all-pairs for the first three)
HUES = ["#257de0", "#f47230", "#00b894", "#6a4ce2"]
GREY = "#d4d4d4"
FIGURES = [  # (file, parameters, special layout)
    ("rq1.1", ["RQ1.1.P1", "RQ1.1.P2", "RQ1.1.P3"], "lifecycle"),
    ("rq1.2", ["RQ1.2.P1", "RQ1.2.P2", "RQ1.2.P3"], None),
    ("rq3.1", ["RQ3.1.P1", "RQ3.1.P2", "RQ3.1.P3", "RQ3.1.P4"], "measured"),
    ("rq3.2", ["RQ3.2.P1", "RQ3.2.P2", "RQ3.2.P3", "RQ3.2.P4"], None),
    ("rq3.3", ["RQ3.3.P1", "RQ3.3.P2", "RQ3.3.P3", "RQ3.3.P4"], None),
    ("rq2.1", ["RQ2.1.P1", "RQ2.1.P2", "RQ2.1.P3"], None),
    ("rq2.2", ["RQ2.2.P1", "RQ2.2.P3"], "relationship"),
    ("rq2.3", ["RQ2.3.P1", "RQ2.3.P2", "RQ2.3.P3", "RQ2.3.P4"], None),
]
LIFECYCLE = ["Analysis", "Design", "Development", "Configuration", "Deployment", "Runtime", "Maintenance"]
MEASURED = {"PhysicalPowerMeter", "HardwareInterface", "SoftwareEstimator"}   # RQ3.1.P2 values that measure
# RQ3.2: relationship per quality attribute. A study coded both Competing and ContextDependent is shown as
# ContextDependent; where the paper pairs relationships with specific attributes, the pairing is given here.
REL = ["Competing", "Complementary", "ContextDependent"]
REL_PAIRS = {("Improved QoS at the Edge", "Performance"): "Complementary",
             ("Improved QoS at the Edge", "ResourceUtilization"): "Competing"}

# Libertinus Sans = the open successor of Linux Biolinum, the sans face of the ACM template (SIL OFL, see fonts/OFL.txt).
from matplotlib import font_manager as _fm
for _f in ("LibertinusSans-Regular.ttf", "LibertinusSans-Bold.ttf"):
    _fm.fontManager.addfont(os.path.join(HERE, "fonts", _f))
plt.rcParams.update({"figure.constrained_layout.use": True, "font.family": "Libertinus Sans", "font.size": 8,
                     "pdf.fonttype": 42, "axes.edgecolor": "#9a9a9a",
                     "axes.linewidth": 0.6, "xtick.color": "#555", "ytick.color": "#191919"})


# Print geometry: the paper's \textwidth is 430.00462pt; figures are drawn at their printed width so that
# text is not scaled (7pt stays 7pt). HALF = one subfigure at 0.48\textwidth.
TEXTWIDTH_IN = 430.00462 / 72.27
HALF = 0.48 * TEXTWIDTH_IN
FULL = TEXTWIDTH_IN
import textwrap


def wrap(s, width=20):
    return "\n".join(textwrap.wrap(s, width)) or s


def save(fig, path):
    # no bbox_inches="tight": it would change the size; constrained layout keeps the figure at its set size
    fig.savefig(path + ".pdf")
    plt.close(fig)


def folded(d, p, min_studies):
    c = d.counts(p)
    keep = {v: k for v, k in c.items() if k >= min_studies}
    rest = [v for v in c if v not in keep]
    if len(rest) < 2:          # folding a single value into "Other" hides it for nothing
        keep, rest = dict(c), []
    return keep, rest


def style(a, xmax):
    for s in ("top", "right"):
        a.spines[s].set_visible(False)
    a.tick_params(axis="y", length=0)
    a.set_xlim(0, xmax * 1.15 + 1)
    a.xaxis.set_major_locator(MaxNLocator(integer=True, nbins=6))
    a.set_xlabel("Studies")


def title(a, d, p, extra=""):
    # the parameter name goes in the LaTeX (sub)caption; the figure only states the denominator
    a.set_xlabel(f"Studies ({len(d.reporting[p])} of {N} report this parameter{extra})")


def bar_panel(a, d, p, colour, xmax, min_studies):
    keep, rest = folded(d, p, min_studies)
    order = sorted(keep, key=lambda v: (keep[v], d.label(p, v).lower()))
    labels = [d.label(p, v) for v in order]
    vals = [keep[v] for v in order]
    cols = [colour] * len(order)
    if rest:
        labels = [f"Other ({len(rest)} values)"] + labels
        vals = [len(set().union(*(d.values[p][v] for v in rest)))] + vals
        cols = [GREY] + cols
    a.barh(range(len(vals)), vals, height=0.7, color=cols)
    for i, v in enumerate(vals):
        a.text(v + 0.3, i, str(v), va="center", fontsize=7.5)
    a.set_yticks(range(len(vals)))
    a.set_yticklabels(labels)
    style(a, xmax)
    title(a, d, p)


def measured_panel(a, d, p, xmax, min_studies):
    split = collections.defaultdict(collections.Counter)
    for t in d.studies:
        tech = d.study_values(t, "RQ3.1.P2")
        m, e = bool(tech & MEASURED), bool(tech - MEASURED)
        cls = "Measured" if m and not e else "Estimated" if e and not m else "Both" if m and e else "Not reported"
        for v in d.study_values(t, p):
            split[v][cls] += 1
    cols = {"Measured": HUES[0], "Estimated": HUES[1], "Both": HUES[2], "Not reported": GREY}
    order = sorted(split, key=lambda v: (sum(split[v].values()), d.label(p, v).lower()))
    for i, v in enumerate(order):
        left = 0
        for cl, col in cols.items():
            if split[v][cl]:
                a.barh(i, split[v][cl], left=left, height=0.75, color=col, edgecolor="white", linewidth=0.6)
                left += split[v][cl]
        a.text(left + 0.3, i, str(left), va="center", fontsize=7)
    a.set_yticks(range(len(order)))
    a.set_yticklabels([d.label(p, v) for v in order])
    used = [cl for cl in cols if any(split[v][cl] for v in split)]
    a.legend([Rectangle((0, 0), 1, 1, color=cols[c]) for c in used], [c + " (RQ3.1.P2)" if i == 0 else c for i, c in enumerate(used)],
             frameon=False, fontsize=6.5, loc="lower right")
    title(a, d, p, "; split by measurement technique")
    style(a, xmax)


def relationship_panel(a, d, xmax):
    p = "RQ2.2.P1"
    split = collections.defaultdict(collections.Counter)
    for t in d.studies:
        rel = d.study_values(t, "RQ2.2.P2")
        for qa in d.study_values(t, p):
            pair = [r for (pre, q), r in REL_PAIRS.items() if t.startswith(pre) and q == qa]
            r = pair[0] if pair else ("ContextDependent" if "ContextDependent" in rel else
                                      next(iter(rel)) if len(rel) == 1 else "Not reported" if not rel else None)
            if r is None:
                raise SystemExit(f"unresolved relationship for {t}: {rel}")
            split[qa][r] += 1
    cols = dict(zip(REL, HUES[:3]))
    cols["Not reported"] = GREY
    order = sorted(split, key=lambda v: (sum(split[v].values()), d.label(p, v).lower()))
    for i, v in enumerate(order):
        left = 0
        for cl, col in cols.items():
            if split[v][cl]:
                a.barh(i, split[v][cl], left=left, height=0.75, color=col, edgecolor="white", linewidth=0.6)
                left += split[v][cl]
        a.text(left + 0.3, i, str(left), va="center", fontsize=7)
    a.set_yticks(range(len(order)))
    a.set_yticklabels([d.label(p, v) for v in order])
    a.legend([Rectangle((0, 0), 1, 1, color=c) for c in cols.values()],
             [d.label("RQ2.2.P2", c) if c in REL else c for c in cols], title="Trade-off Relationship (RQ2.2.P2)",
             title_fontsize=6.5, frameon=False, fontsize=6.5, loc="lower right")
    title(a, d, p, "; split by trade-off relationship")
    style(a, xmax)


def lifecycle_panel(a, d):
    p1, p2 = "RQ1.1.P1", "RQ1.1.P2"
    c1, c2 = d.counts(p1), d.counts(p2)
    stages = [s for s in LIFECYCLE if c1.get(s) or c2.get(s)]
    x = range(len(stages))
    w = 0.4
    for dx, c, p, col in ((-w / 2, c1, p1, HUES[0]), (w / 2, c2, p2, HUES[1])):
        a.bar([i + dx for i in x], [c.get(s, 0) for s in stages], w, color=col,
              label=f"{d.name(p)} ({p}), {len(d.reporting[p])} of {N} studies")
        for i, s in enumerate(stages):
            if c.get(s):
                a.text(i + dx, c[s] + 0.4, str(c[s]), ha="center", fontsize=6.5)
    a.set_xticks(list(x))
    a.set_xticklabels(stages, rotation=30, ha="right")
    a.set_ylabel("Studies")
    a.yaxis.set_major_locator(MaxNLocator(integer=True, nbins=5))
    for s in ("top", "right"):
        a.spines[s].set_visible(False)
    a.annotate("", xy=(len(stages) - 0.5, -0.36), xytext=(-0.5, -0.36), xycoords=("data", "axes fraction"),
               arrowprops=dict(arrowstyle="->", color="#9a9a9a", lw=0.8), annotation_clip=False)
    a.set_title("Lifecycle stage (ordered)", fontsize=8, loc="left")
    a.legend(frameon=False, fontsize=6.5, loc="lower left", bbox_to_anchor=(0, 1.1))



def single(d, p, out, name, colour=HUES[0], min_studies=2, width=FULL):
    """One parameter on its own: horizontal bars, studies per value, drawn at printed width."""
    keep, rest = folded(d, p, min_studies)
    rows = len(keep) + (1 if rest else 0)
    fig, a = plt.subplots(figsize=(width, 0.17 * rows + 0.45))
    bar_panel(a, d, p, colour, max(d.counts(p).values()), min_studies)
    save(fig, os.path.join(out, name))


def cli(doc):
    ap = argparse.ArgumentParser(description=doc, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--export", default=os.path.join(HERE, "..", "5-data-analysis", "Atlas_ti_export_dec_16.xlsx"))
    ap.add_argument("--min-studies", type=int, default=2, help="fold values reported by fewer studies into 'Other' (default 2)")
    return ap


def compact_panel(a, d, p, colour, xmax, top=6, header=None, split=None, nrows=None):
    """Space-saving panel: value label printed above its bar (no y-axis label column), top-N values + a line
    for the rest. split = (classify(title, value) -> class, {class: colour}) stacks each bar by a study-level class."""
    c = d.counts(p)
    order = sorted(c, key=lambda v: (-c[v], d.label(p, v).lower()))
    shown, rest = order[:top], order[top:]
    if len(rest) == 1:
        shown, rest = order, []
    rows = [(d.label(p, v), c[v], colour.get(v, GREY) if isinstance(colour, dict) else colour) for v in shown]
    if rest:   # no bar: a union of several values is not comparable with single-value bars
        lo, hi = min(c[v] for v in rest), max(c[v] for v in rest)
        rng = f"{lo} study each" if hi == 1 else f"{lo} studies each" if lo == hi else f"{lo}\u2013{hi} studies each"
        rows.append((f"+ {len(rest)} more values ({rng})", None, None))
    for i, (lab_, v, col) in enumerate(rows):
        y = -i
        if v is None:
            _t(a, 0, y + 0.40, lab_, fontsize=6.5, va="bottom", ha="left", color="#555", style="italic")
            continue
        if split:
            classify, cols = split
            value = next(x for x in shown if d.label(p, x) == lab_)
            cnt = collections.Counter(classify(t, value) for t in d.values[p][value])
            left = 0
            for cl, cc in cols.items():
                if cnt[cl]:
                    a.barh(y, cnt[cl], left=left, height=0.32, color=cc, align="edge", edgecolor="white", linewidth=0.5)
                    left += cnt[cl]
        else:
            a.barh(y, v, height=0.32, color=col, align="edge")
        _t(a, 0, y + 0.40, lab_, fontsize=7, va="bottom", ha="left")
        _t(a, v + xmax * 0.02, y + 0.16, str(v), fontsize=7, va="center")
    a.set_ylim(-(nrows or len(rows)) + 0.9, 1.05)   # same row pitch in every panel of a figure
    a.set_xlim(0, xmax * 1.12)
    a.axis("off")
    a.set_title(header or d.name(p), fontsize=7.5, loc="left", fontweight="bold")




def _t(a, *args, **kw):
    # texts are kept out of constrained layout: otherwise a long label shrinks the panel and the bars with it
    t = a.text(*args, **kw)
    t.set_in_layout(False)
    return t


GAP_IN = 0.15   # horizontal gap between sub-figures, inches


def compact_figure(d, params, out, name, top=6, colours=None, splits=None, legend=None, caption="", legend_host=None):
    """Writes <name>.pN.pdf per parameter (the paper's sub-figures; sub-caption 'RQx.y.Pz · n of 39 studies' is set
    in LaTeX) and <name>.pdf, the same panels combined with those sub-captions drawn in.
    splits = {param: (classify, colours)}; legend = (title, {label: colour}) explains the split panel; it is drawn
    under that panel, or in the empty rows of legend_host (a shorter panel). caption: kept for reference only."""
    k = len(params)
    nr = max(min(len(d.counts(p)), top + 1) for p in params)
    w = (FULL - (k - 1) * GAP_IN) / k
    h = 0.26 * nr + 0.2
    xmax = max(max(d.counts(p).values()) for p in params)
    lp = next(iter(splits or {}), None) if legend else None
    cols_ = legend[1] if legend else {}
    ncol = len(cols_) if len(cols_) <= 3 else 2
    lh = (0.06 + 0.13 * -(-len(cols_) // ncol)) if lp and not legend_host else 0
    top_m, cap = 0.17, 0.22
    handles = lambda: [Rectangle((0, 0), 1, 1, color=c) for c in cols_.values()]

    def draw(fig, a, i, p):
        compact_panel(a, d, p, (colours or HUES)[i % len(HUES)], xmax, top, split=(splits or {}).get(p), nrows=nr)
        if legend_host == p:   # legend in the empty rows under a short panel, titled with the panel it explains
            used = min(len(d.counts(p)), top + 1)
            a.legend(handles(), list(cols_), title=f"Bars in ({'abcdefgh'[params.index(lp)]}):", title_fontsize=6.5,
                     alignment="left", loc="upper left", bbox_to_anchor=(0, -used + 0.55), bbox_transform=a.transData,
                     frameon=False, fontsize=6.5, handlelength=1, handletextpad=0.4, borderaxespad=0, borderpad=0,
                     labelspacing=0.3)
        elif p == lp and not legend_host:
            x0 = a.get_position().x0
            fig.legend(handles(), list(cols_), loc="lower left", bbox_to_anchor=(x0, a.get_position().y0 - lh / fig.get_figheight()),
                       ncol=ncol, frameon=False, fontsize=6.5, handlelength=1, handletextpad=0.4, columnspacing=1.0,
                       borderaxespad=0, borderpad=0)

    H = h + lh                                   # separate sub-figures, same axes box in every panel
    for i, p in enumerate(params):
        fig = plt.figure(figsize=(w, H), layout="none")
        draw(fig, fig.add_axes([0, lh / H, 1, (H - lh - top_m) / H]), i, p)
        save(fig, os.path.join(out, f"{name}.{d.pid(p).split('.')[-1].lower()}"))

    Hc = H + cap                                 # combined figure, sub-captions drawn under each panel
    fig = plt.figure(figsize=(FULL, Hc), layout="none")
    for i, p in enumerate(params):
        x0 = i * (w + GAP_IN) / FULL
        a = fig.add_axes([x0, (lh + cap) / Hc, w / FULL, (H - lh - top_m) / Hc])
        draw(fig, a, i, p)
        fig.text(x0 + w / FULL / 2, 0.03 / Hc, f"({'abcdefgh'[i]}) {d.pid(p)} \u00b7 {len(d.reporting[p])} of {N} studies",
                 ha="center", va="bottom", fontsize=7.5)
    save(fig, os.path.join(out, name))
