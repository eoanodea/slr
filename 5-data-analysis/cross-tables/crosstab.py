#!/usr/bin/env python3
"""Cross-tables of coded parameters from an ATLAS.ti Code-Document export.

Counting rule: a study contributes once per value (study-level presence, >=1 coding).
Usage (defaults point at the files in this repository):
  python3 crosstab.py [--export ../Atlas_ti_export_dec_1.xlsx] [--bib final-dataset.bib] [--out .]
Outputs:
  OUT/all-pairings/<A>__<B>.csv   every pair of parameters (values x values, cells = citekeys)
  OUT/tables/<name>.tex          the paper's cross-tables (LaTeX), see PAPER_TABLES
  OUT/value-counts.csv           studies per value and per parameter (n of N)
"""
import sys, re, csv, os, itertools, argparse, collections
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from slr_data import Data, N_STUDIES, PAPER_ID, norm

HERE = os.path.dirname(os.path.abspath(__file__))
# (file name, row parameter, column parameter) -- rows = first parameter, as in the submitted paper
PAPER_TABLES = [
    ("rq1/rq1.1.p1_p3_mapping", "RQ1.1.P1", "RQ1.1.P3"),
    ("rq1/rq1.1.p2_p3_mapping", "RQ1.1.P2", "RQ1.1.P3"),
    ("rq1/rq1.2.p1_p2_mapping", "RQ1.2.P1", "RQ1.2.P2"),
    ("rq1/rq1.2.p2_p3_mapping", "RQ1.2.P2", "RQ1.2.P3"),
    ("rq1/rq1.1.p1_rq1.2.p1_mapping", "RQ1.1.P1", "RQ1.2.P1"),
    ("rq1/rq1.1.p2_rq1.2.p2_mapping", "RQ1.1.P2", "RQ1.2.P2"),
    ("rq2/rq2.1.p1_p2_mapping", "RQ2.1.P1", "RQ2.1.P2"),
    ("rq2/rq2.1.p2_p3_mapping", "RQ2.1.P2", "RQ2.1.P3"),
    ("rq2/rq2.2.p1_p3_mapping", "RQ2.2.P1", "RQ2.2.P3"),
    ("rq2/rq2.2.p1_p2_mapping", "RQ2.2.P1", "RQ2.2.P2"),
    ("rq2/rq2.3.p1_p2_mapping", "RQ2.3.P1", "RQ2.3.P2"),
    ("rq2/rq2.1.p1_rq2.2.p1_mapping", "RQ2.1.P1", "RQ2.2.P1"),
    ("rq2/rq2.1.p1_rq2.3.p1_mapping", "RQ2.1.P1", "RQ2.3.P1"),
    ("rq3/rq3.1.p1_p2_mapping", "RQ3.1.P1", "RQ3.1.P2"),
    ("rq3/rq3.2.p2_p1_mapping", "RQ3.2.P2", "RQ3.2.P1"),
    ("rq3/rq3.3.p1_p2_mapping", "RQ3.3.P1", "RQ3.3.P2"),
]
NOTES = {  # study-specific caveats printed under a table (decided in row 6)
    "rq3/rq3.2.p2_p1_mapping": "In \\cite{s_r_chaudhry_improved_nodate}, performance improves together with energy (complementary), while resource utilisation is balanced against it (competing); because coding is per study, its cells also show the two other combinations.",
}

def bib_title_keys(path):
    txt = open(path, encoding="utf-8").read()
    out = {}
    for m in re.finditer(r"@\w+\{([^,]+),(.*?)\n\}", txt, re.S):
        t = re.search(r"\btitle\s*=\s*[{\"](.*?)[}\"],?\s*\n", m.group(2), re.S)
        if t:
            out[norm(re.sub(r"[{}\\]", "", t.group(1)))[:40]] = m.group(1)
    return out

def tex(s):
    return s.replace("&", r"\&").replace("%", r"\%").replace("_", r"\_").replace("/", r"/\allowbreak{}")

def hdr(label, k):
    # rotate column headers when there are many columns (needs graphicx, loaded by acmart)
    return r"\rotatebox{90}{\parbox{3.2cm}{\raggedright " + label + "}}" if k > 7 else label

def crosstab(coded, a, b):
    va = {v: k for v, k in coded[a].items() if k}
    vb = {v: k for v, k in coded[b].items() if k}
    cells = {(x, y): sorted(va[x] & vb[y]) for x in va for y in vb}
    both = set().union(*va.values()) & set().union(*vb.values()) if va and vb else set()
    return va, vb, cells, both

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--export", default=os.path.join(HERE, "..", "Atlas_ti_export_dec_1.xlsx"))
    ap.add_argument("--bib", default=os.path.join(HERE, "..", "..", "4-data-extraction", "dataset", "final-dataset.bib"))
    ap.add_argument("--out", default=HERE)
    a = ap.parse_args()
    d = Data(a.export)
    tk = bib_title_keys(a.bib)
    key = {}
    for t in d.studies:
        k = tk.get(norm(t)[:40]) or next((v for kk, v in tk.items() if norm(t)[:25] in kk), None)
        if not k:
            sys.exit(f"no citekey in {a.bib} for: {t}")
        key[t] = k
    coded = {p: {v: {key[t] for t in s} for v, s in d.values[p].items()} for p in d.values}
    L = d.label
    pname = d.names
    params = d.params()
    os.makedirs(os.path.join(a.out, "all-pairings"), exist_ok=True)
    os.makedirs(os.path.join(a.out, "tables"), exist_ok=True)
    # value counts
    with open(os.path.join(a.out, "value-counts.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["parameter", "paper id", "parameter name", "value", "label", "studies", "studies reporting parameter", f"% of {N_STUDIES}"])
        for p in params:
            for v, k in sorted(coded[p].items(), key=lambda x: (-len(x[1]), x[0])):
                if k:
                    w.writerow([p, PAPER_ID.get(p, p), pname.get(p, ""), v, L(p, v), len(k), len(d.reporting[p]), round(100 * len(k) / N_STUDIES, 1)])
    # all pairings
    for p, q in itertools.combinations(params, 2):
        va, vb, cells, both = crosstab(coded, p, q)
        with open(os.path.join(a.out, "all-pairings", f"{p}__{q}.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow([f"{p} \\ {q}  (studies reporting both: {len(both)} of {N_STUDIES})"] + [f"{y} ({len(vb[y] & both)})" for y in vb])
            for x in va:
                w.writerow([f"{x} ({len(va[x] & both)})"] + ["; ".join(cells[(x, y)]) for y in vb])
    # paper tables
    for fname, p, q in PAPER_TABLES:
        va, vb, cells, both = crosstab(coded, p, q)
        rows = [x for x in sorted(va, key=lambda v: L(p, v).lower()) if any(cells[(x, y)] for y in vb)]
        cols = [y for y in sorted(vb, key=lambda v: L(q, v).lower()) if any(cells[(x, y)] for x in va)]
        if len(cols) > len(rows):   # put the parameter with fewer values in the columns
            p, q, va, vb, rows, cols = q, p, vb, va, cols, rows
            cells = {(x, y): c for (y, x), c in cells.items()}
        k = len(cols)
        star = ""
        pid, qid = PAPER_ID.get(p, p), PAPER_ID.get(q, q)
        # column widths follow content: first column fits the longest row label (capped), the others are
        # proportional to their longest cell (number of citations) or header, so short columns stay narrow
        rlab = {x: f"{tex(L(p, x))} ({len(va[x] & both)})" for x in rows}
        first_em = min(max(len(L(p, x)) + 5 for x in rows) * 0.52, 15.0)
        def cell_len(x, y):
            n = len(cells[(x, y)])
            return n * 3.4 + 1 if n else 1
        weights = [max(max(cell_len(x, y) for x in rows), (max(len(w) for w in L(q, y).split()) + 5) * 1.25) for y in cols]
        tot = sum(weights)
        widths = [r"\dimexpr(\linewidth-%.1fem-%d\tabcolsep)*%d/%d\relax" % (first_em, 2 * (k + 1), round(100 * w), round(100 * tot)) for w in weights]
        out = []
        out.append(f"% Generated by crosstab.py from the ATLAS.ti Code-Document export. Do not edit by hand. Needs \\usepackage{{array}} (graphicx is loaded by acmart).")
        out.append(f"\\begin{{table{star}}}[t]")
        out.append(r"\centering")
        out.append(r"\footnotesize")
        out.append(r"\renewcommand{\arraystretch}{1.05}")
        out.append(r"\setlength{\tabcolsep}{4pt}")
        out.append(r"\begin{tabular}{>{\raggedright\arraybackslash}p{%.1fem} | " % first_em + " ".join(r">{\raggedright\arraybackslash}p{" + w + "}" for w in widths) + "}")
        out.append(r"\hline")
        out.append(f"\\textbf{{{pid}}} & \\multicolumn{{{k}}}{{l}}{{\\textbf{{{tex(pname.get(q, q))} ({qid})}}}} \\\\")
        out.append(f"\\cline{{2-{k + 1}}}")
        out.append(" & " + " &\n".join(hdr(f"\\textbf{{{tex(L(q, y))}}} ({len(vb[y] & both)})", k) for y in cols) + r" \\")
        out.append(r"\hline")
        for x in rows:
            cs = [("\\cite{" + ", ".join(cells[(x, y)]) + "}") if cells[(x, y)] else "--" for y in cols]
            out.append(rlab[x] + " &\n" + " &\n".join(cs) + r" \\")
        out.append(r"\hline")
        out.append(r"\end{tabular}")
        out.append(f"\\caption{{{tex(pname.get(p, p))} ({pid}) by {tex(pname.get(q, q))} ({qid}): studies coded with both values. "
                   f"Numbers in brackets give studies per value; {len(both)} of {N_STUDIES} studies report both parameters, and a study can appear in more than one cell.}}")
        if fname in NOTES:
            out[-1] = out[-1][:-1] + " " + NOTES[fname] + "}"
        out.append(f"\\label{{tab:{os.path.basename(fname)}}}")
        out.append(f"\\end{{table{star}}}")
        path = os.path.join(a.out, "tables", fname + ".tex")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")
    print(f"{len(params)} parameters, {len(list(itertools.combinations(params, 2)))} pairings, {len(PAPER_TABLES)} paper tables -> {a.out}")

if __name__ == "__main__":
    main()
