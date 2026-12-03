#!/usr/bin/env python3
"""
Diff of the components of this checkout against a release, one line per COPI IRI.

    python3 scripts/release_diff.py [<release tag>] > docs/release-candidate-v2/diff-vs-<tag>.csv

Release: copi-core.ttl, copi-vocab.ttl and copi-enriched.owl at <tag> (default v2026-10-03), read
with git show. Candidate: copi-core.ttl, v2/copi-core-v2.ttl, copi-vocab.ttl, copi-enriched.owl and
copi-obsolete.ttl of the working tree. An IRI is in a side when it is the subject of a triple
there. Its parents are the named classes it is asserted under: rdfs:subClassOf a named class and
the named members of the intersection of an owl:equivalentClass. status: new, obsolete
(owl:deprecated in the candidate), missing (in the release and absent from the candidate) or kept,
followed by what changed (English label, pt-br label lost or changed, parents).
The counts go to stderr.
"""
import csv
import io
import subprocess
import sys
from pathlib import Path

from rdflib import Graph, OWL, RDF, RDFS, Literal, URIRef
from rdflib.collection import Collection

ROOT = Path(__file__).resolve().parents[1]
C = "src/ontology/components/"
NS = "https://www.inf.ufrgs.br/ontologies/copi/"
tag = sys.argv[1] if len(sys.argv) > 1 else "v2026-10-03"
fmt = lambda p: "xml" if p.endswith(".owl") else "turtle"

old, new = Graph(), Graph()
for p in ("copi-core.ttl", "copi-vocab.ttl", "copi-enriched.owl"):
    old.parse(io.BytesIO(subprocess.run(["git", "-C", str(ROOT), "show", f"{tag}:{C}{p}"], capture_output=True, check=True).stdout), format=fmt(p))
for p in ("copi-core.ttl", "v2/copi-core-v2.ttl", "copi-vocab.ttl", "copi-enriched.owl", "copi-obsolete.ttl"):
    new.parse(ROOT / C / p, format=fmt(p))


def iris(g):
    return {str(s) for s in g.subjects() if isinstance(s, URIRef) and str(s).startswith(NS + "COPI_")}


def labels(g, s, lang):
    return "|".join(sorted(str(o) for o in g.objects(URIRef(s), RDFS.label) if getattr(o, "language", None) == lang))


def name(g, u):
    return next((str(o) for o in sorted(g.objects(u, RDFS.label)) if getattr(o, "language", None) == "en"), str(u).rsplit("/", 1)[-1])


def parents(g, s):
    s, out = URIRef(s), set()
    for o in g.objects(s, RDFS.subClassOf):
        if isinstance(o, URIRef):
            out.add(o)
    for o in g.objects(s, OWL.equivalentClass):
        if isinstance(o, URIRef):
            out.add(o)
        else:
            lst = g.value(o, OWL.intersectionOf)
            if lst is not None:
                out |= {m for m in Collection(g, lst) if isinstance(m, URIRef)}
    return "; ".join(sorted(name(g, p) for p in out))


A, B = iris(old), iris(new)
dep = {str(s) for s in new.subjects(OWL.deprecated, Literal(True))}
eq = lambda g, S: {s for s in S if (URIRef(s), OWL.equivalentClass, None) in g}
w = csv.writer(sys.stdout)
w.writerow(["iri", "status", "label_en_release", "label_en_candidate", "label_pt_release", "label_pt_candidate", "parents_release", "parents_candidate"])
n = dict.fromkeys(("new", "obsolete", "kept", "missing", "en changed", "pt lost", "pt changed", "parents changed"), 0)
for s in sorted(A | B):
    status = "obsolete" if s in dep else "new" if s not in A else "missing" if s not in B else "kept"
    row = [labels(old, s, "en"), labels(new, s, "en"), labels(old, s, "pt-br"), labels(new, s, "pt-br"), parents(old, s), parents(new, s)]
    n[status] += 1
    if status == "kept":
        what = [k for k, hit in (("label en changed", row[0] != row[1]), ("pt-br label lost", bool(row[2]) and not row[3]),
                                 ("pt-br label changed", bool(row[2]) and bool(row[3]) and row[2] != row[3]),
                                 ("parents changed", row[4] != row[5])) if hit]
        for k, short in (("label en changed", "en changed"), ("pt-br label lost", "pt lost"), ("pt-br label changed", "pt changed"), ("parents changed", "parents changed")):
            n[short] += k in what
        if what:
            status = "kept: " + ", ".join(what)
    w.writerow([s.replace(NS, ""), status] + row)
print(f"release {len(A)} | candidate {len(B)} | " + " | ".join(f"{k} {v}" for k, v in n.items()), file=sys.stderr)
ea, eb = eq(old, A), eq(new, B)
print(f"with owl:equivalentClass: release {len(ea)} -> candidate {len(eb)} ({len(ea - eb)} of the release no longer, {len(eb & A - ea)} the other way)", file=sys.stderr)
