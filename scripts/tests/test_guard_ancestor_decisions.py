# scripts/tests/test_guard_ancestor_decisions.py
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
import guard_ancestor_decisions as g1

HEAD = """<?xml version="1.0"?>
<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" xmlns:rdfs="http://www.w3.org/2000/01/rdf-schema#"
         xmlns:owl="http://www.w3.org/2002/07/owl#" xmlns:xsd="http://www.w3.org/2001/XMLSchema#">
"""
C = "https://www.inf.ufrgs.br/ontologies/copi/"
ASM = "https://spec.industrialontologies.org/ontology/construct/Assembly"
MA = "https://spec.industrialontologies.org/ontology/construct/MaterialArtifact"
PIPE = C + "COPI_0000321"  # not core: not checked


def owl(tmp_path, name, classes, deprecated=()):
    body = ""
    for c, parents in classes.items():
        body += f'<owl:Class rdf:about="{c}">' + "".join(f'<rdfs:subClassOf rdf:resource="{p}"/>' for p in parents)
        if c in deprecated:
            body += '<owl:deprecated rdf:datatype="http://www.w3.org/2001/XMLSchema#boolean">true</owl:deprecated>'
        body += "</owl:Class>\n"
    p = tmp_path / name
    p.write_text(HEAD + body + "</rdf:RDF>\n")
    return str(p)


def table(tmp_path, rows):
    p = tmp_path / "t.tsv"
    p.write_text("grupo\tancestral\tclasses\tn_classes\tdecisao\trazao\tdata\treferencia\n"
                 + "".join("\t".join(r) + "\n" for r in rows))
    return str(p)


def run(tmp_path, rel, cand, rows, dep=()):
    return g1.main([owl(tmp_path, "r.owl", rel), owl(tmp_path, "c.owl", cand, dep), "--table", table(tmp_path, rows),
                    "--tag", "", "--repo", str(tmp_path)])


REL = {C + "COPI_0000072": [ASM], ASM: [MA]}
CAND = {C + "COPI_0000072": [MA]}


def test_loss_without_row_fails(tmp_path):
    assert run(tmp_path, REL, CAND, []) == 1


def test_loss_with_row_passes(tmp_path):
    assert run(tmp_path, REL, CAND, [("A1", "iof:Assembly", "", "1", "registrada", "x", "2026-12-07", "r")]) == 0


def test_row_for_another_class_does_not_cover(tmp_path):
    assert run(tmp_path, REL, CAND, [("A1", "iof:Assembly", "copi:COPI_0000073", "1", "x", "x", "d", "r")]) == 1


def test_row_for_another_ancestor_does_not_cover(tmp_path):
    assert run(tmp_path, REL, CAND, [("A9", "iof:MaterialArtifact", "", "1", "x", "x", "d", "r")]) == 1


def test_obsolete_rows_cover_only_obsolete_classes(tmp_path):
    rows = [("A10", "*", "obsoletas", "1", "registrada", "x", "d", "r")]
    assert run(tmp_path, REL, CAND, rows) == 1                                   # live in the candidate
    assert run(tmp_path, REL, {C + "COPI_0000072": []}, rows, dep={C + "COPI_0000072"}) == 0


def test_rest_ancestors_are_not_checked(tmp_path):
    assert run(tmp_path, {C + "COPI_0000999": [PIPE]}, {C + "COPI_0000999": []}, []) == 0


def test_equivalence_counts_as_ancestor(tmp_path):
    p = tmp_path / "r2.owl"
    p.write_text(HEAD + f'<owl:Class rdf:about="{C}COPI_0000072"><owl:equivalentClass rdf:resource="{ASM}"/></owl:Class>\n</rdf:RDF>\n')
    assert g1.main([str(p), owl(tmp_path, "c.owl", CAND), "--table", table(tmp_path, []), "--tag", "",
                    "--repo", str(tmp_path)]) == 1
