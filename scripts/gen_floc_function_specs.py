"""
gen_floc_function_specs.py — build the copi-floc-functions component.

For every function class F selected, the component gets one class

    <F> position specification  ⊑  copi:COPI_0009009
        ⊓ ∀ iof:requirementSatisfiedBy . ( obo:BFO_0000196 some F )

plus the annotation copi:COPI_0009050 (required function kind) from the
specification class to F. Restriction and annotation are written from the same
function class in the same pass, so they cannot diverge. The classes are never
written by hand: edit this script and regenerate.

Function classes. A function class is a class that reaches copi:COPI_0001012
(flow-operating function) through named rdfs:subClassOf links, read across all
the source files together: copi-core v2, copi-vocab and copi-enriched by
default (--sources to change). So a term function of copi-vocab or
copi-enriched qualifies through the parent that copi-core v2 asserts for it.
--list takes the function classes from a versioned file, one per line with its
label and the reason it is generated (scripts/floc_function_specs.tsv, what
`make floc-functions` uses); --only takes them from the command line; both
accept function classes of any source. With neither, the classes generated are
the function classes declared in the first source (copi-core v2).

IDs. The specification class of the function COPI_<n> is COPI_<n + offset>,
zero-padded to seven digits, whatever the component the function comes from.
The offset has no default: it is the ID block decision and must be passed
explicitly (10000 since 2026-12-01, see src/ontology/ID-RANGES.md).

Usage (from the repository root):

    python3 scripts/gen_floc_function_specs.py --id-offset N \
        --list scripts/floc_function_specs.tsv                              # the committed component
    python3 scripts/gen_floc_function_specs.py --id-offset N                # all of copi-core v2
    python3 scripts/gen_floc_function_specs.py --id-offset N \
        --only COPI_0001033 COPI_0000025                                    # a selection, any source
    python3 scripts/gen_floc_function_specs.py --id-offset N --check ...    # exit 1 if the file is stale

Standard library only. Turtle sources are read by their layout (one statement
block per subject starting at column 0, as gen.py and the hand-written
components have it); RDF/XML sources with xml.etree. The script stops with an
error when a selected class has no en and pt-br label or is not a function.
"""

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMPONENTS = ROOT / "src/ontology/components"
SOURCES = [COMPONENTS / "v2/copi-core-v2.ttl", COMPONENTS / "copi-vocab.ttl", COMPONENTS / "copi-enriched.owl"]
OUT = COMPONENTS / "copi-floc-functions.ttl"

FUNCTION_ROOT = "COPI_0001012"
VERSION = "1.0.0-rc.1"
VERSION_DATE = "2026-12-01"
COPI_NS = "https://www.inf.ufrgs.br/ontologies/copi/"

TTL_BLOCK = re.compile(r"^copi:(COPI_\d{7})[ \t](.*?)(?=^\S|\Z)", re.M | re.S)
TTL_LABELS = re.compile(r"rdfs:label\s+((?:\"[^\"]*\"@[A-Za-z-]+\s*,?\s*)+)")
TTL_LITERAL = re.compile(r"\"([^\"]*)\"@([A-Za-z-]+)")
TTL_PARENTS = re.compile(r"rdfs:subClassOf\s+(.*?)(?=\s;\s*\n\s+[A-Za-z-]+:[A-Za-z]|\s\.\s*(?:#[^\n]*)?\n|\Z)", re.S)
RDF = "{http://www.w3.org/1999/02/22-rdf-syntax-ns#}"
RDFS = "{http://www.w3.org/2000/01/rdf-schema#}"
OWL = "{http://www.w3.org/2002/07/owl#}"
XML_LANG = "{http://www.w3.org/XML/1998/namespace}lang"


class Classes:
    """Labels, declarations and named parents of COPI classes, merged over the sources."""

    def __init__(self):
        self.labels, self.parents, self.declared_in = {}, {}, {}

    def add(self, cid, source, declared=False, labels=(), parents=()):
        for lang, text in labels:
            self.labels.setdefault(cid, {}).setdefault(lang, text)
        self.parents.setdefault(cid, set()).update(parents)
        if declared:
            self.declared_in.setdefault(cid, source)

    def read_turtle(self, path):
        for m in TTL_BLOCK.finditer(path.read_text(encoding="utf-8")):
            cid, body = m.group(1), m.group(2)
            labels = [(lang, text) for lab in TTL_LABELS.findall(body) for text, lang in TTL_LITERAL.findall(lab)]
            parents = set()
            for objects in TTL_PARENTS.findall(body):
                named = re.sub(r"\[[^\[\]]*(?:\[[^\[\]]*\][^\[\]]*)*\]", " ", objects)  # drop restrictions
                parents.update(re.findall(r"copi:(COPI_\d{7})", named))
            self.add(cid, path, bool(re.match(r"a\s+owl:Class\b", body)), labels, parents)

    def read_rdfxml(self, path):
        for el in ET.parse(path).getroot():
            about = el.get(RDF + "about", "")
            if not about.startswith(COPI_NS + "COPI_"):
                continue
            cid = about[len(COPI_NS):]
            declared = el.tag == OWL + "Class" or any(
                c.tag == RDF + "type" and c.get(RDF + "resource") == "http://www.w3.org/2002/07/owl#Class" for c in el)
            labels = [(c.get(XML_LANG), c.text) for c in el if c.tag == RDFS + "label" and c.get(XML_LANG) and c.text]
            parents = {c.get(RDF + "resource")[len(COPI_NS):] for c in el
                       if c.tag == RDFS + "subClassOf" and (c.get(RDF + "resource") or "").startswith(COPI_NS + "COPI_")}
            self.add(cid, path, declared, labels, parents)

    def is_function(self, cid, seen=()):
        if cid == FUNCTION_ROOT:
            return True
        return any(self.is_function(p, seen + (cid,)) for p in self.parents.get(cid, ()) if p not in seen)


def read_sources(sources):
    classes = Classes()
    for path in sources:
        if path.suffix == ".ttl":
            classes.read_turtle(path)
        else:
            classes.read_rdfxml(path)
    if FUNCTION_ROOT not in classes.declared_in:
        sys.exit(f"error: function root {FUNCTION_ROOT} is not declared in the sources")
    return classes


def function_labels(classes, cid):
    """(label_en, label_pt) of a function class; exits when it is not one or lacks a label."""
    if cid not in classes.declared_in:
        sys.exit(f"error: {cid} is not declared as a class in the sources")
    if not classes.is_function(cid):
        sys.exit(f"error: {cid} does not reach {FUNCTION_ROOT} (flow-operating function) by named subClassOf links")
    labels = classes.labels.get(cid, {})
    if "en" not in labels or "pt-br" not in labels:
        sys.exit(f"error: function class {cid} has no en and pt-br rdfs:label")
    return labels["en"], labels["pt-br"]


def camel(label):
    return "".join(w[:1].upper() + w[1:] for w in re.split(r"[\s-]+", label))


def spec_labels(label_en, label_pt):
    stem_en = label_en[: -len(" function")] if label_en.endswith(" function") else label_en
    en = f"{stem_en} position specification"
    if label_pt.startswith("função de "):
        pt = "especificação de posição de " + label_pt[len("função de "):]
    else:
        pt = "especificação de posição com " + label_pt
    return en, pt


def spec_block(fid, label_en, label_pt, offset):
    sid = "COPI_%07d" % (int(fid[5:]) + offset)
    en, pt = spec_labels(label_en, label_pt)
    def_en = f"A functional location specification such that everything that satisfies it bears some {label_en}."
    def_pt = f"Uma especificação do local de instalação tal que tudo o que a satisfaz porta alguma {label_pt}."
    return sid, f'''# {en}
copi:{sid} a owl:Class ;
    rdfs:label "{en}"@en,
        "{pt}"@pt-br ;
    rdfs:subClassOf copi:COPI_0009009,
        [ a owl:Restriction ;
            owl:onProperty iof-constr:requirementSatisfiedBy ;
            owl:allValuesFrom [ a owl:Restriction ;
                    owl:onProperty obo:BFO_0000196 ;
                    owl:someValuesFrom copi:{fid} ] ] ;
    copi:COPI_0009050 copi:{fid} ;
    rdfs:isDefinedBy copi:copi-floc-functions ;
    dcterms:source "generated by scripts/gen_floc_function_specs.py from copi:{fid} ({label_en})" ;
    rdfs:comment "{def_en}"@en,
        "{def_pt}"@pt-br ;
    iof-av:firstOrderLogicAxiom "{camel(en)}(x) → FunctionalLocationSpecification(x) ∧ ∀y(requirementSatisfiedBy(x,y) → ∃f({camel(label_en)}(f) ∧ bearerOf(y,f)))" ;
    iof-av:semiFormalNaturalLanguageAxiom "if x is a '{en}' then x is a 'functional location specification' and every y such that x is 'requirement satisfied by' y is 'bearer of' some '{label_en}'"@en,
        "se x é uma '{pt}' então x é uma 'especificação do local de instalação' e todo y tal que x tem 'requisito satisfeito por' y é 'portador de' alguma '{label_pt}'"@pt-br ;
    iof-av:isPrimitive true ;
    iof-av:naturalLanguageDefinition "{def_en}"@en,
        "{def_pt}"@pt-br .
'''


HEADER = '''@prefix copi: <https://www.inf.ufrgs.br/ontologies/copi/> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix iof-av: <https://spec.industrialontologies.org/ontology/annotation/> .
@prefix iof-constr: <https://spec.industrialontologies.org/ontology/construct/> .
@prefix obo: <http://purl.obolibrary.org/obo/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

#==============================================================================
# COPI-FLOC-FUNCTIONS — required function of a position, one class per function
#
# GENERATED FILE. Do not edit: change scripts/gen_floc_function_specs.py and
# regenerate. The function classes are read from copi-core v2, copi-vocab and
# copi-enriched. ID of a specification class = ID of its function class + {offset}.
# Function classes covered in this build: {count}.
#==============================================================================

copi:copi-floc-functions a owl:Ontology ;
    owl:versionIRI <https://www.inf.ufrgs.br/ontologies/copi/releases/{date}/copi-floc-functions> ;
    owl:imports <https://www.inf.ufrgs.br/ontologies/copi/copi-floc> ;
    owl:versionInfo "{version}" ;
    dcterms:title "COPI Functional Location — required function classes"@en,
        "COPI Local de Instalação — classes de função exigida"@pt-br ;
    dcterms:license <https://creativecommons.org/licenses/by/4.0/> ;
    rdfs:comment "Generated component of copi-floc. Each class types a functional location specification by the function its position requires: everything that satisfies the specification bears some function of that kind. The function classes belong to copi-core (v2), copi-vocab and copi-enriched and are only declared here, so the component can be loaded with copi-floc alone; load those components with it to get the function hierarchy."@en,
        "Componente gerado do copi-floc. Cada classe tipa uma especificação do local de instalação pela função que a sua posição exige: tudo o que satisfaz a especificação porta alguma função desse tipo. As classes de função pertencem ao copi-core (v2), ao copi-vocab e ao copi-enriched e são apenas declaradas aqui, de modo que o componente pode ser carregado só com o copi-floc; carregue esses componentes junto para obter a hierarquia de funções."@pt-br .

#==============================================================================
# FUNCTION CLASSES (declared only; defined in their own components)
#==============================================================================

'''


def build(classes, selected, offset):
    parts, ids = [], []
    for fid in selected:
        sid, block = spec_block(fid, *function_labels(classes, fid), offset)
        if sid in classes.declared_in or sid in classes.parents:
            sys.exit(f"error: {sid} (for {fid}) is already used in the sources")
        ids.append(sid)
        parts.append(block)
    out = HEADER.format(offset=offset, count=len(selected), version=VERSION, date=VERSION_DATE)
    out += "".join(f"copi:{fid} a owl:Class .\n" for fid in selected)
    out += "\n#" + "=" * 78 + "\n# POSITION SPECIFICATION CLASSES\n#" + "=" * 78 + "\n\n"
    out += "\n".join(parts)
    return out, ids


def read_list(path, classes):
    """IDs of a list file: `ID<TAB>label<TAB>reason` lines, # comments. Stops on a malformed
    line, a missing reason, a duplicate, or a label that is not the class's English label."""
    ids = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        fields = [f.strip() for f in line.split("\t")]
        if len(fields) != 3 or not re.fullmatch(r"COPI_\d{7}", fields[0]) or not fields[1] or not fields[2]:
            sys.exit(f"{path}:{n}: expected 'COPI_NNNNNNN<TAB>label<TAB>reason'")
        cid, label, _reason = fields
        if cid in ids:
            sys.exit(f"{path}:{n}: {cid} is listed twice")
        actual = classes.labels.get(cid, {}).get("en")
        if actual != label:
            sys.exit(f"{path}:{n}: {cid} is labelled {actual!r} in the sources, not {label!r}")
        ids.append(cid)
    if not ids:
        sys.exit(f"{path}: no function class listed")
    return ids


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--id-offset", type=int, required=True,
                    help="added to a function class's number to get its specification class's number")
    ap.add_argument("--only", nargs="+", metavar="COPI_NNNNNNN",
                    help="generate only for these function classes, of any source (default: all of the first source)")
    ap.add_argument("--list", type=Path, metavar="FILE",
                    help="generate for the function classes of this file (ID, label and reason per line)")
    ap.add_argument("--sources", nargs="+", type=Path, default=SOURCES,
                    help="files the function classes are read from (.ttl or RDF/XML)")
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--check", action="store_true", help="exit 1 if the output file is stale")
    args = ap.parse_args()

    if args.only and args.list:
        ap.error("--only and --list are exclusive")
    classes = read_sources(args.sources)
    if args.list:
        selected = sorted(read_list(args.list, classes))
    elif args.only:
        selected = sorted(args.only)
    else:
        selected = sorted(c for c, src in classes.declared_in.items() if src == args.sources[0] and classes.is_function(c))

    text, ids = build(classes, selected, args.id_offset)
    if args.check:
        current = args.out.read_text(encoding="utf-8") if args.out.exists() else ""
        if current != text:
            sys.exit(f"stale: {args.out} does not match the generator output")
        print(f"up to date: {args.out}")
        return
    args.out.write_text(text, encoding="utf-8")
    print(f"wrote {args.out}: {len(ids)} function classes ({ids[0]}–{ids[-1]})")


if __name__ == "__main__":
    main()
