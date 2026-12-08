#!/usr/bin/env python3
"""
Writes src/ontology/components/copi-obsolete.ttl from the list COPIeditor prepares, and checks
that no IRI of a release is missing from the candidate.

    python3 scripts/gen_obsolete_component.py <prepared ttl of COPIeditor> [<release tag>] [<labels csv>] [<reasons csv>]

<prepared ttl>: eval/round-odr027-2026-12-01/recovery/obsolescence/copi-obsolete.prepared.ttl
(obsolescence_module.py): one owl:deprecated class per IRI of the release that the export no
longer has, with dcterms:isReplacedBy, oboInOwl:consider or no pointer. This script adds the
ontology header and the declarations, replaces the comment of each class (the reason of the
author's table, which stays in COPIeditor) by a neutral public text, and then counts: every COPI IRI of copi-core, copi-vocab
and copi-enriched at <release tag> (default v2026-10-03) must be a subject in the components of
this checkout. Exit code 1 when one is missing.

<labels csv> (optional): COPIeditor enrichment/ontologies/copi-context/release-labels.csv, every rdfs:label of
the live classes of release v2026-10-11 (iri, lang, label). Author's decisions of 2026-12-07 (round 2, items 3b and
3c), only for the classes of this module: the class gets as rdfs:label@pt-br its pt-br label of the release followed
by " (termo obsoleto)"; and every label of the release that is not an rdfs:label of the class comes back to it as
skos:altLabel, in the same language.

<reasons csv> (optional): COPIeditor eval/round-odr027-2026-12-01/recovery/obsolescence/obsolete-iris.csv. For a
class with no successor (pointer "none"), the reason of the author's table is written, as it is, after "No
successor." in the comment (author's decision of 2026-12-07, round 2, item 3f, P3.4).
"""
import csv
import io
import subprocess
import sys
from pathlib import Path

import rdflib
from rdflib import Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, SKOS

ROOT = Path(__file__).resolve().parents[1]
C = ROOT / "src" / "ontology" / "components"
NS = "https://www.inf.ufrgs.br/ontologies/copi/"
OIO = Namespace("http://www.geneontology.org/formats/oboInOwl#")
tag = sys.argv[2] if len(sys.argv) > 2 else "v2026-10-03"

g = rdflib.Graph().parse(sys.argv[1], format="turtle")
onto = URIRef(NS + "copi-obsolete")
for t in list(g.triples((onto, None, None))):
    g.remove(t)
# The comment of each class is public, neutral and uniform; the reasons of the author's table stay in COPIeditor.
names = rdflib.Graph()
for name, fmt in (("copi-core.ttl", "turtle"), ("copi-vocab.ttl", "turtle"), ("copi-enriched.owl", "xml"), ("v2/copi-core-v2.ttl", "turtle")):
    names.parse(C / name, format=fmt)


def label_of(u):
    labs = sorted(str(o) for o in names.objects(u, RDFS.label) if getattr(o, "language", None) == "en")
    assert labs, f"{u} has no English label in the components"
    return labs[0]


reasons = {}
if len(sys.argv) > 4:
    reasons = {r["iri"]: r["reason"].strip() for r in csv.DictReader(open(sys.argv[4], encoding="utf-8"))
               if r["pointer"] == "none" and r["reason"].strip()}
for s in sorted(set(g.subjects(OWL.deprecated, None))):
    for c in list(g.objects(s, RDFS.comment)):
        g.remove((s, RDFS.comment, c))
    replaced, consider = sorted(g.objects(s, DCTERMS.isReplacedBy)), sorted(g.objects(s, OIO.consider))
    if replaced:
        tail = "Replaced by " + ", ".join(f"'{label_of(t)}'" for t in replaced) + "."
    elif consider:
        tail = "No exact successor; consider " + ", ".join(f"'{label_of(t)}'" for t in consider) + "."
    else:
        tail = "No successor." + (f" {reasons[str(s)[len(NS):]]}" if str(s)[len(NS):] in reasons else "")
    g.add((s, RDFS.comment, Literal(f"Obsolete since this version (a class of release {tag}). {tail}", lang="en")))
if len(sys.argv) > 3:
    labels = [r for r in csv.DictReader(open(sys.argv[3], encoding="utf-8")) if (URIRef(NS + r["iri"]), OWL.deprecated, None) in g]
    for r in labels:                                   # 3b: the pt-br label of the release, marked obsolete
        s = URIRef(NS + r["iri"])
        if r["lang"] == "pt-br" and not any(getattr(o, "language", None) == "pt-br" for o in g.objects(s, RDFS.label)):
            g.add((s, RDFS.label, Literal(r["label"] + " (termo obsoleto)", lang="pt-br")))
    for r in labels:                                   # 3c: every label of the release that is not a label now
        s, lit = URIRef(NS + r["iri"]), Literal(r["label"], lang=r["lang"] or None)
        if (s, RDFS.label, lit) not in g:
            g.add((s, SKOS.altLabel, lit))
g.add((onto, RDF.type, OWL.Ontology))
g.add((onto, DCTERMS.title, Literal("COPI — obsolete classes", lang="en")))
g.add((onto, DCTERMS.description, Literal(
    f"Classes of COPI release {tag} that the corpus of copi-core v2 no longer has. Each one is kept on its IRI as an "
    "owl:deprecated class, with dcterms:isReplacedBy when another class replaces it exactly, oboInOwl:consider when there is a "
    "class to look at that is not an exact substitute, and no pointer otherwise. Generated (scripts/gen_obsolete_component.py) "
    "from the list COPIeditor prepares out of the author's function identity table; never edited by hand. The rdfs:comment of each "
    "class says only since when it is obsolete and what its successor is.", lang="en")))
g.add((onto, DCTERMS.license, URIRef("https://creativecommons.org/licenses/by/4.0/")))
g.add((onto, OWL.versionInfo, Literal("0.1.0-rc.1")))
g.add((OIO.consider, RDF.type, OWL.AnnotationProperty))
g.add((OIO.consider, RDFS.label, Literal("consider", lang="en")))
for p in (DCTERMS.isReplacedBy, DCTERMS.title, DCTERMS.description, DCTERMS.license):
    g.add((p, RDF.type, OWL.AnnotationProperty))
g.bind("copi", Namespace(NS)); g.bind("oboInOwl", OIO); g.bind("dcterms", DCTERMS)
g.serialize(C / "copi-obsolete.ttl", format="turtle")


def show(path):
    return subprocess.run(["git", "-C", str(ROOT), "show", f"{tag}:{path}"], capture_output=True, text=True, check=True).stdout


release, new = rdflib.Graph(), rdflib.Graph()
release.parse(io.StringIO(show("src/ontology/components/copi-core.ttl")), format="turtle")
release.parse(io.StringIO(show("src/ontology/components/copi-vocab.ttl")), format="turtle")
release.parse(io.StringIO(show("src/ontology/components/copi-enriched.owl")), format="xml")
for name, fmt in (("copi-core.ttl", "turtle"), ("copi-vocab.ttl", "turtle"), ("copi-enriched.owl", "xml"),
                  ("v2/copi-core-v2.ttl", "turtle"), ("copi-obsolete.ttl", "turtle")):
    new.parse(C / name, format=fmt)
iris = lambda gr: {s for s in set(gr.subjects()) if isinstance(s, URIRef) and str(s).startswith(NS + "COPI_")}
R, N = iris(release), iris(new)
count = lambda q: int(next(iter(new.query(q)))[0])
dep = count("SELECT (COUNT(DISTINCT ?c) AS ?n) WHERE { ?c <http://www.w3.org/2002/07/owl#deprecated> true }")
rep = count("SELECT (COUNT(DISTINCT ?c) AS ?n) WHERE { ?c <http://purl.org/dc/terms/isReplacedBy> ?x ; <http://www.w3.org/2002/07/owl#deprecated> true }")
con = count("SELECT (COUNT(DISTINCT ?c) AS ?n) WHERE { ?c <http://www.geneontology.org/formats/oboInOwl#consider> ?x }")
deprecated = set(new.subjects(OWL.deprecated, None))
targets = set(new.objects(None, DCTERMS.isReplacedBy)) | set(new.objects(None, OIO.consider))
bad_targets = sorted(str(t)[len(NS):] for t in targets if t not in N or t in deprecated)
enriched = rdflib.Graph().parse(C / "copi-enriched.owl", format="xml")
twice = sorted(str(s)[len(NS):] for s in g.subjects(OWL.deprecated, None) if (s, RDF.type, OWL.Class) in enriched)
print(f"release {tag}: {len(R)} COPI IRIs | present in this checkout: {len(R & N)} | missing: {len(R - N)}")
print(f"deprecated: {dep} (of the release: {len(deprecated & R)}) | with isReplacedBy: {rep} | with consider: {con} | with no pointer: {dep - rep - con}")
print(f"pointer targets missing or deprecated: {bad_targets} | deprecated here and declared in the export too: {twice}")
if len(sys.argv) > 3:
    print(f"labels: pt-br marked obsolete: {sum(1 for _, o in g.subject_objects(RDFS.label) if getattr(o, 'language', None) == 'pt-br')} "
          f"| skos:altLabel: {len(list(g.triples((None, SKOS.altLabel, None))))}")
if len(sys.argv) > 4:
    print(f"reasons written on classes with no successor: {sum(1 for x in deprecated if str(x)[len(NS):] in reasons)} "
          f"| reasons of the table for classes not in this module: {sorted(k for k in reasons if URIRef(NS + k) not in deprecated)}")
sys.exit(1 if R - N or bad_targets or twice else 0)
