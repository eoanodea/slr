#!/usr/bin/env python3
"""RQ3 figures, one PDF per sub-question, into rq3/output/:
  rq3.1.pdf  Energy Management Strategy (P1), Tactic Category (P2), Implementation Technologies (P3)
  rq3.2.pdf  Quality Attribute (P1, bars split by trade-off relationship), Trade-off Relationship (P2),
             Trade-off Strategy (ATLAS.ti RQ3.2.P4, reported as RQ3.2.P3 in the paper)
  rq3.3.pdf  Challenge Type (P1), Adoption Phase (P2), Challenge Status (P3), Mitigation Approach (P4)
Each panel shows the most frequent values by number of studies; the rest is summarised in one line
(full counts: 5-data-analysis/cross-tables/value-counts.csv).
Usage: python3 6-data-visualisation/rq3/rq3.py [--top 6]
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from viz_common import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")


def relationship_split(d):
    """Relationship per quality attribute, per study. A study coded both Competing and ContextDependent is
    shown as ContextDependent; where a paper pairs relationships with specific attributes, REL_PAIRS applies."""
    cols = {"Competing": HUES[0], "Complementary": HUES[1], "Context-dependent": HUES[2], "Not reported": GREY}
    name = {"Competing": "Competing", "Complementary": "Complementary", "ContextDependent": "Context-dependent"}
    def classify(t, qa):
        pair = [r for (pre, q), r in REL_PAIRS.items() if t.startswith(pre) and q == qa]
        rel = d.study_values(t, "RQ3.2.P2")
        if pair:
            return name[pair[0]]
        if not rel:
            return "Not reported"
        if "ContextDependent" in rel:
            return "Context-dependent"
        if len(rel) == 1:
            return name[next(iter(rel))]
        raise SystemExit(f"unresolved trade-off relationship for {t}: {rel}")
    return classify, cols


if __name__ == "__main__":
    ap = cli(__doc__)
    ap.add_argument("--top", type=int, default=6, help="values shown per panel (default 6)")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    d = Data(a.export)
    compact_figure(d, ["RQ3.1.P1", "RQ3.1.P2", "RQ3.1.P3"], OUT, "rq3.1", a.top)
    split = relationship_split(d)
    compact_figure(d, ["RQ3.2.P1", "RQ3.2.P2", "RQ3.2.P4"], OUT, "rq3.2", a.top,
                   colours=[HUES[0], {"Competing": HUES[0], "Complementary": HUES[1], "ContextDependent": HUES[2]}, HUES[3]], splits={"RQ3.2.P1": split},
                   legend=("Quality Attribute, by relationship:", split[1]))
    compact_figure(d, ["RQ3.3.P1", "RQ3.3.P2", "RQ3.3.P3", "RQ3.3.P4"], OUT, "rq3.3", a.top)
    print("RQ3 figures ->", OUT)
