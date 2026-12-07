#!/usr/bin/env python3
"""
Guard 1 of the release candidate (2026-12-07): no class IRI that is live in release v2026-10-11 loses, in the
candidate, a BFO, IOF Core or COPI core ancestor without a row in docs/release-candidate-v2/ancestor-decisions.tsv.

    python3 scripts/guard_ancestor_decisions.py RELEASE_REASONED CANDIDATE_REASONED [--table TSV] [--tag TAG]

RELEASE_REASONED and CANDIDATE_REASONED are the HermiT builds of copi-edit.owl, at the release tag and in the
candidate, made as the 2026-12-07 audit made them (from src/ontology):

    robot --catalog catalog-v001.xml merge -i copi-edit.owl \
      reason --reasoner hermit --axiom-generators "SubClass EquivalentClass" --include-indirect true \
             --exclude-tautologies structural -o <out>

Ancestors: named rdfs:subClassOf and owl:equivalentClass edges, transitively (an equivalence counts both ways), as
in COPIeditor recovery/candidate-audit-2026-12-07/scripts/ancestors.py. Groups of an ancestor: BFO (obo:BFO_), IOF
Core (spec.industrialontologies.org/ontology/), COPI core (an owl:Class of copi-core.ttl at TAG or in the working
tree, or of v2/copi-core-v2.ttl in the working tree). Other ancestors are not checked.

A loss (class C, ancestor A) is covered by a row when A is in the row's `ancestral` (or it is "*") and the row's
`classes` names C, or is empty and C is live in the candidate, or is "obsoletas" and C is owl:deprecated in the
candidate. A class of the release that the candidate does not have at all is covered only by a row naming it.
Exit 0 when every loss is covered, 1 otherwise (the uncovered losses go to stdout), 2 on bad input.
"""
import argparse
import csv
import io
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

from rdflib import Graph, OWL, RDF, RDFS, URIRef

ROOT = Path(__file__).resolve().parents[1]
NS = "https://www.inf.ufrgs.br/ontologies/copi/"
BFO = "http://purl.obolibrary.org/obo/BFO_"
IOF = "https://spec.industrialontologies.org/ontology/"
PREFIXES = {"copi:": NS, "obo:": "http://purl.obolibrary.org/obo/", "iof:": IOF + "construct/"}


def expand(curie):
    for p, base in PREFIXES.items():
        if curie.startswith(p):
            return URIRef(base + curie[len(p):])
    return URIRef(curie)


def short(u):
    s = str(u)
    for p, base in sorted(PREFIXES.items(), key=lambda kv: -len(kv[1])):
        if s.startswith(base):
            return p + s[len(base):]
    return s


def ancestors(g):
    par = defaultdict(set)
    for s, o in g.subject_objects(RDFS.subClassOf):
        if isinstance(s, URIRef) and isinstance(o, URIRef):
            par[s].add(o)
    for s, o in g.subject_objects(OWL.equivalentClass):
        if isinstance(s, URIRef) and isinstance(o, URIRef):
            par[s].add(o)
            par[o].add(s)
    memo = {}

    def up(x, stack=()):
        if x in memo:
            return memo[x]
        r = set()
        for p in par.get(x, ()):
            if p == x or p in stack:
                continue
            r.add(p)
            r |= up(p, stack + (x,))
        memo[x] = r
        return r

    return lambda c: up(c) - {OWL.Thing, c}


def classes_of(data, fmt="turtle"):
    g = Graph()
    g.parse(data=data, format=fmt)
    return {s for s in g.subjects(RDF.type, OWL.Class) if isinstance(s, URIRef)}


def core_classes(repo, tag):
    comp = Path(repo) / "src/ontology/components"
    out = set()
    for p in (comp / "copi-core.ttl", comp / "v2/copi-core-v2.ttl"):
        if p.exists():
            out |= classes_of(p.read_text(encoding="utf-8"))
    if tag:
        r = subprocess.run(["git", "-C", str(repo), "show", f"{tag}:src/ontology/components/copi-core.ttl"],
                           capture_output=True, text=True)
        if r.returncode == 0:
            out |= classes_of(r.stdout)
    return out


def group(a, core):
    s = str(a)
    if s.startswith(BFO):
        return "BFO"
    if s.startswith(IOF):
        return "IOF Core"
    if a in core:
        return "COPI core"
    return None


def read_table(path):
    rows = []
    for r in csv.DictReader(open(path, encoding="utf-8"), delimiter="\t"):
        anc = r["ancestral"].split()
        rows.append({"grupo": r["grupo"], "any": anc == ["*"], "anc": {expand(x) for x in anc if x != "*"},
                     "classes": r["classes"].strip()})
    return rows


def covered(rows, c, a, status):
    for r in rows:
        if not (r["any"] or a in r["anc"]):
            continue
        cl = r["classes"]
        if cl == "obsoletas":
            if status == "obsolete":
                return r["grupo"]
        elif cl == "":
            if status == "live":
                return r["grupo"]
        elif c in {expand(x) for x in cl.split()}:
            return r["grupo"]
    return None


def check(release, candidate, rows, core):
    clsR = {s for s in release.subjects(RDF.type, OWL.Class) if isinstance(s, URIRef) and str(s).startswith(NS)}
    depR = set(release.subjects(OWL.deprecated, None))
    clsC = {s for s in candidate.subjects(RDF.type, OWL.Class) if isinstance(s, URIRef) and str(s).startswith(NS)}
    depC = set(candidate.subjects(OWL.deprecated, None))
    aR, aC = ancestors(release), ancestors(candidate)
    bad, ok = [], 0
    for c in sorted(clsR - depR, key=str):
        status = "absent" if c not in clsC else ("obsolete" if c in depC else "live")
        lost = aR(c) - (aC(c) if c in clsC else set())
        for a in sorted(lost, key=str):
            g = group(a, core)
            if g is None:
                continue
            if covered(rows, c, a, status):
                ok += 1
            else:
                bad.append((c, a, g, status))
    return bad, ok


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("release_reasoned")
    ap.add_argument("candidate_reasoned")
    ap.add_argument("--table", default=str(ROOT / "docs/release-candidate-v2/ancestor-decisions.tsv"))
    ap.add_argument("--tag", default="v2026-10-11")
    ap.add_argument("--repo", default=str(ROOT))
    a = ap.parse_args(argv)
    try:
        R = Graph().parse(a.release_reasoned, format="xml")
        C = Graph().parse(a.candidate_reasoned, format="xml")
        rows = read_table(a.table)
    except Exception as exc:  # noqa: BLE001
        print(f"guard 1: cannot read input: {exc}", file=sys.stderr)
        return 2
    bad, ok = check(R, C, rows, core_classes(a.repo, a.tag))
    print(f"guard 1: BFO / IOF Core / COPI core ancestors lost by live classes of {a.tag}: "
          f"{ok + len(bad)}; with a row in the table: {ok}; without: {len(bad)}")
    for c, anc, g, st in bad:
        print(f"  {short(c)} ({st} in the candidate) lost {short(anc)} ({g}) and no row of {a.table} covers it")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
