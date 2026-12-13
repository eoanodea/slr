#!/usr/bin/env python3
"""RQ3 figures into rq3/output/:
  rq3.1.pdf  Instrumentation Level (P1, bars split by whether the study measures or estimates energy),
             Measurement Technique (P2), Data Collection (P3)
  rq3.2.pdf  Tool Type (P1), Deployment Method (P2), Analysis Capability (P3), Granularity (P4)
  rq3.3.pdf  Evaluation Dimension (P1), Evaluation Target (P2), Normalization Basis (P3), Business Relevance (P4)
Each figure is written combined (rqX.Y.pdf) and as one sub-figure per parameter (rqX.Y.pN.pdf).
Each panel shows the most frequent values by number of studies; the rest is summarised in one line
(full counts: 5-data-analysis/cross-tables/value-counts.csv).
Usage: python3 6-data-visualisation/rq3/rq3.py [--top 6]
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from viz_common import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")


def measured_split(d):
    cols = {"Measured": HUES[3], "Estimated": HUES[1], "Both": "#c9c0f4"}
    def classify(t, value=None):
        tech = d.study_values(t, "RQ2.1.P2")
        m, e = bool(tech & MEASURED), bool(tech - MEASURED)
        return "Measured" if m and not e else "Estimated" if e and not m else "Both"
    return classify, cols


if __name__ == "__main__":
    ap = cli(__doc__)
    ap.add_argument("--top", type=int, default=6, help="values shown per panel (default 6)")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    d = Data(a.export)
    split = measured_split(d)
    compact_figure(d, ["RQ2.1.P1", "RQ2.1.P2", "RQ2.1.P3"], OUT, "rq3.1", a.top, caption="Measurement methods (RQ3.1). Bars show the number of studies per value; a study can appear in more than one bar. Bars in (a) are split by whether the study measures or estimates energy (Measurement Technique).",
                   colours=[HUES[3], HUES[0], HUES[2]], splits={"RQ2.1.P1": split},
                   legend=("Instrumentation Level:", split[1]))
    compact_figure(d, ["RQ2.2.P1", "RQ2.2.P2", "RQ2.2.P3", "RQ2.2.P4"], OUT, "rq3.2", a.top, caption="Tools used for energy consumption analysis (RQ3.2). Bars show the number of studies per value; a study can appear in more than one bar.")
    compact_figure(d, ["RQ2.3.P1", "RQ2.3.P2", "RQ2.3.P3", "RQ2.3.P4"], OUT, "rq3.3", a.top, caption="Energy efficiency metrics (RQ3.3). Bars show the number of studies per value; a study can appear in more than one bar.")
    print("RQ3 figures ->", OUT)
