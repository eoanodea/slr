"""Shared loader for the ATLAS.ti Code-Document export (study-level coding).

Counting rule: a study counts once per value (it has >= 1 coding of that code).
Codes are named <ParamID>_<ParamName>[_<Value>]; the bare <ParamID>_<ParamName> is the
parameter (parent) code, applied to every paragraph that reports the parameter.
"""
import csv, os, re, unicodedata, collections
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_EXPORT = os.path.join(HERE, "Atlas_ti_export_dec_1.xlsx")
DEFAULT_LABELS = os.path.join(HERE, "cross-tables", "labels.csv")
DEFAULT_NAMES = os.path.join(HERE, "cross-tables", "parameter-names.csv")
N_STUDIES = 39
SKIP = {"RQ3.2.P3"}                  # Trade-off Severity: dropped from the paper
PAPER_ID = {"RQ3.2.P4": "RQ3.2.P3"}  # ATLAS.ti RQ3.2.P4 is reported as RQ3.2.P3 in the paper
RQ_SWAP = {"RQ2": "RQ3", "RQ3": "RQ2"}  # revision: RQ2 (measurement) and RQ3 (solutions) swapped in the paper


def paper_id(p):
    """ATLAS.ti parameter ID -> ID printed in the paper."""
    q = PAPER_ID.get(p, p)
    return RQ_SWAP.get(q[:3], q[:3]) + q[3:]


def norm(s):
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower())


class Data:
    def __init__(self, export=DEFAULT_EXPORT, labels=DEFAULT_LABELS, names=DEFAULT_NAMES):
        ws = openpyxl.load_workbook(export, data_only=True).active
        rows = list(ws.iter_rows(values_only=True))
        self.titles = [None if (h is None or str(h).strip() == "Totals") else re.sub(r"\s*\nGr=\d+", "", str(h)).strip()
                       for h in rows[0][1:]]
        self.studies = [t for t in self.titles if t]
        if len(self.studies) != N_STUDIES:
            raise SystemExit(f"expected {N_STUDIES} studies, found {len(self.studies)}")
        self.values = collections.defaultdict(dict)   # param -> value -> set(titles)
        self.reporting = collections.defaultdict(set)  # param -> set(titles) with the parent code
        for r in rows[1:]:
            if not r[0]:
                continue
            name = re.sub(r"●|\s*Gr=\d+", "", str(r[0])).strip()
            if name == "Totals":
                continue
            parts = name.split("_")
            have = {self.titles[i] for i, v in enumerate(r[1:]) if self.titles[i] and isinstance(v, (int, float)) and v >= 1}
            if len(parts) == 2:
                self.reporting[parts[0]] |= have
            elif have:
                self.values[parts[0]]["_".join(parts[2:])] = have
        self.labels = {}
        if labels and os.path.exists(labels):
            for r in csv.DictReader(open(labels, encoding="utf-8-sig")):
                self.labels[(r["parameter"], r["value"])] = r["label"]
        self.names = {"RQ3.2.P4": "Trade-off Strategy"}
        if names and os.path.exists(names):
            for r in csv.DictReader(open(names, encoding="utf-8-sig")):
                self.names[r["parameter"].split(" ")[0]] = r["paper name (revised)"]

    def params(self):
        return sorted(p for p in self.values if p not in SKIP)

    def label(self, p, v):
        return self.labels.get((p, v)) or re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", v)

    def name(self, p):
        return self.names.get(p, p)

    def pid(self, p):
        return paper_id(p)

    def counts(self, p):
        return {v: len(s) for v, s in self.values[p].items()}

    def study_values(self, title, p):
        return {v for v, s in self.values[p].items() if title in s}

    def find(self, title_prefix):
        m = [t for t in self.studies if norm(t).startswith(norm(title_prefix))]
        if len(m) != 1:
            raise SystemExit(f"title prefix not unique: {title_prefix} -> {m}")
        return m[0]
