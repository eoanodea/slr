#!/usr/bin/env python3
"""RQ1 figures into rq1/output/:
  rq1.1.pdf  Energy Consideration Stage (P1), Energy Intervention Stage (P2), Energy Optimisation Technique (P3)
  rq1.2.pdf  Component Type (P1), Energy Consumption Source (P2), Component Relationship (P3)
Each figure is written combined (rqX.Y.pdf) and as one sub-figure per parameter (rqX.Y.pN.pdf).
Each panel shows the top values by number of studies; the remaining values are summarised in one line
(full counts: 5-data-analysis/cross-tables/value-counts.csv).
Usage: python3 6-data-visualisation/rq1/rq1.py [--top 6]
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from viz_common import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")

if __name__ == "__main__":
    ap = cli(__doc__)
    ap.add_argument("--top", type=int, default=6, help="values shown per panel (default 6)")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    d = Data(a.export)
    compact_figure(d, ["RQ1.1.P1", "RQ1.1.P2", "RQ1.1.P3"], OUT, "rq1.1", a.top, caption="Lifecycle stages at which energy efficiency is considered (RQ1.1). Bars show the number of studies per value; a study can appear in more than one bar.")
    compact_figure(d, ["RQ1.2.P1", "RQ1.2.P2", "RQ1.2.P3"], OUT, "rq1.2", a.top, caption="Architectural elements considered when measuring energy consumption (RQ1.2). Bars show the number of studies per value; a study can appear in more than one bar.")
    print("RQ1 figures ->", OUT)
