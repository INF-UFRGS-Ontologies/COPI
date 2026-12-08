# Generates copi-core-v2.ttl from the spec "Spec copi-core v2" (rev. 2026-11-03c).
# Run: python3 -I gen.py > copi-core-v2.ttl
import textwrap, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # -I drops the script dir; the ann_* tables live beside gen.py
import ann_ops  # registers all annotations in ann_functions.ANN
from ann_functions import ANN
from ann_ops import HEADER

OUT = []
def w(s=""): OUT.append(s)

PREFIXES = """@prefix copi: <https://www.inf.ufrgs.br/ontologies/copi/> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix iof-av: <https://spec.industrialontologies.org/ontology/annotation/> .
@prefix iof-constr: <https://spec.industrialontologies.org/ontology/construct/> .
@prefix obo: <http://purl.obolibrary.org/obo/> .
@prefix ro: <http://purl.obolibrary.org/obo/> .
@prefix meno: <https://raw.githubusercontent.com/stap-m/midlevel-energy-ontology/main/ontology/src/midlevel-energy.owl/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
"""

# BFO / RO / IOF handles
PROCESS="obo:BFO_0000015"; QUALITY="obo:BFO_0000019"; MATENT="obo:BFO_0000040"; OBJECT="obo:BFO_0000030"
REALIZED_IN="obo:BFO_0000054"; REALIZES="obo:BFO_0000055"; HAS_PART_OCC="obo:BFO_0000117"
HAS_PARTICIPANT="obo:BFO_0000057"; BEARER_OF="obo:BFO_0000196"; INHERES_IN="obo:BFO_0000197"; CONCRETIZES="obo:BFO_0000059"
NEG_REG="ro:RO_0019002"; POS_REG="ro:RO_0019001"; CAUSALLY="ro:RO_0002410"
DF="iof-constr:DesignedFunction"; MA="iof-constr:MaterialArtifact"; ICE="iof-constr:InformationContentEntity"
DESC_ICE="iof-constr:DescriptiveInformationContentEntity"; DIR_ICE="iof-constr:DirectiveInformationContentEntity"
DESCRIBES="iof-constr:describes"; PRESCRIBES="iof-constr:prescribes"; ISABOUT="iof-constr:isAbout"
HASVALEXP="iof-constr:hasValueExpressionAtAllTimes"; MVE="iof-constr:MeasuredValueExpression"
# existing COPI
PORTION_FLUID="copi:COPI_0000037"; PORTION_LIQ="copi:COPI_0000038"; PORTION_GAS="copi:COPI_0000039"; PORTION_SOLID="copi:COPI_0000040"; PORTION_MIXTURE="copi:COPI_0000808"
CONTAINMENT_FN="copi:COPI_0000025"; FLOWCTRL_FN="copi:COPI_0000026"; INDICATION_FN="copi:COPI_0000028"; INSTR_FN="copi:COPI_0000029"
SIGTX_FN="copi:COPI_0000030"; RELIEF_FN="copi:COPI_0000032"; INSTRUMENT="copi:COPI_0000091"; MEAS_INSTR="copi:COPI_0000024"
PRESSURE_Q="copi:COPI_0000053"

ids = {}
_next = [1000]
def nid(key):
    ids[key] = f"copi:COPI_{_next[0]:07d}"; _next[0]+=1; return ids[key]

# The annotation property that records which term of the Functional Basis a class renders is used from the first
# class on, but it was added on 2026-11-17: its IRI is fixed here and checked when it is allocated at the end, so
# that no earlier IRI moves.
FBTERM = "copi:COPI_0001072"

def esc(s): return s.replace('\\','\\\\').replace('"','\\"')

MISSING = []   # (key, field) pairs with no annotation — check.py fails on any

def annotate(key, en, nld=None, sfd=None, note=None, adapted=None, primitive=True, source="ODR-024", is_class=True):
    """Emit the bilingual annotation block for `key` from ANN (plus the English fields passed in)."""
    a = ANN.get(key, {})
    nld_en = nld or a.get("nld_en"); nld_pt = a.get("nld_pt")
    sfd_en = sfd or a.get("sfd_en"); sfd_pt = a.get("sfd_pt")
    note_en = a.get("note_en") or note; note_pt = a.get("note_pt")
    sfd_prop = "iof-av:semiFormalNaturalLanguageDefinition" if not primitive else "iof-av:semiFormalNaturalLanguageAxiom"
    def lit(prop, val, lang):
        if val: w(f'    {prop} "{esc(val)}"@{lang} ;')
        else: MISSING.append((key, prop + "@" + lang))
    lit("iof-av:naturalLanguageDefinition", nld_en, "en"); lit("iof-av:naturalLanguageDefinition", nld_pt, "pt-br")
    if nld_en: lit("rdfs:comment", nld_en, "en")
    if nld_pt: lit("rdfs:comment", nld_pt, "pt-br")
    lit(sfd_prop, sfd_en, "en"); lit(sfd_prop, sfd_pt, "pt-br")
    if a.get("fol"): w(f'    iof-av:{"firstOrderLogicDefinition" if not primitive else "firstOrderLogicAxiom"} "{esc(a["fol"])}"@en ;')
    else: MISSING.append((key, "fol"))
    lit("skos:example", a.get("ex_en"), "en"); lit("skos:example", a.get("ex_pt"), "pt-br")
    lit("iof-av:explanatoryNote", note_en, "en"); lit("iof-av:explanatoryNote", note_pt, "pt-br")
    if is_class:
        w(f"    iof-av:isPrimitive {'true' if primitive else 'false'} ;")
        if primitive:
            lit("iof-av:primitiveRationale", a.get("rat_en"), "en"); lit("iof-av:primitiveRationale", a.get("rat_pt"), "pt-br")
    ad = adapted or a.get("adapted")
    if ad: w(f'    iof-av:adaptedFrom "{esc(ad)}" ;')
    srcs = list(a.get("sources") or [])
    if source and not any(x.startswith(source) for x in srcs): srcs.insert(0, source)
    if not srcs: MISSING.append((key, "dcterms:source"))
    for sr in srcs: w(f'    dcterms:source "{esc(sr)}" ;')
    w(f"    rdfs:isDefinedBy copi:copi-core ;")

# Correspondents of Table 5 of Hirtz et al. (NIST TN 1447): the words the Functional Basis lists
# beside each function term "as an aid for mapping from terms that are not in the reconciled
# function set". They are alternative labels of the function class, each with its source; a
# correspondent points to a candidate function and is not evidence that a term has it. The table
# repeats some words under more than one term (allow, capture, constrain, emit, interrupt,
# isolate, locate, move): those are alternative labels of every class that lists them.
# The table itself (hirtz-correspondents.csv, as pdftotext -layout reads it from the PDF of the note) is
# not kept in this repository: it is read from the COPIeditor repository, where it is versioned under
# eval/round-odr027-2026-12-01/recovery/hirtz/. COPI_HIRTZ_CORRESPONDENTS names another copy; the
# default is a COPIeditor checkout beside this repository. Without the table the file cannot be
# regenerated; the alternative labels already in copi-core-v2.ttl do not depend on it.
import csv as _csv
CORR_SOURCE = "Hirtz et al. (2002), NIST Technical Note 1447, Table 5, column Correspondents"
CORR_SHA256 = "6f364e2b1d205a7171e34d9d10dd22cdb89f2c3d0963c1a0faef58b7cdeb1424"
CORR_FILE = os.environ.get("COPI_HIRTZ_CORRESPONDENTS") or os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "..", "COPIeditor", "eval",
    "round-odr027-2026-12-01", "recovery", "hirtz", "hirtz-correspondents.csv"))
if not os.path.isfile(CORR_FILE):
    sys.exit(f"gen.py: the table of correspondents is not at {CORR_FILE}; set COPI_HIRTZ_CORRESPONDENTS "
             "(COPIeditor, eval/round-odr027-2026-12-01/recovery/hirtz/hirtz-correspondents.csv)")
import hashlib as _hashlib
with open(CORR_FILE, "rb") as _fb:
    if _hashlib.sha256(_fb.read()).hexdigest() != CORR_SHA256:
        sys.exit(f"gen.py: {CORR_FILE} is not the table the alternative labels were generated from (sha256 differs)")
CORR = {}
with open(CORR_FILE, encoding="utf-8") as _fh:
    for _r in _csv.DictReader(_fh):
        _path = "Function/" + "/".join(x for x in dict.fromkeys((_r["primary"], _r["secondary"], _r["tertiary"])) if x)
        CORR[_path] = [x.strip().lower() for x in _r["correspondents"].split(",") if x.strip()]
CORR_USED = set()

# P3.3 (author's decision of 2026-12-07): in pt-br, the verb classes take the infinitive of the verb, "função de
# separar", not "função de separação". Only the rdfs:label@pt-br changes (cls() reads this table); the tuples below
# keep the noun form, which the semi-formal pt-br texts quote. Table: COPIeditor
# recovery/candidate-corrections-2026-12-07/round2/step3/3d-fb-function-labels-pt.tsv.
PT_INFINITIVE = {
 "copi:COPI_0001013": "função de ramificar",  # função de ramificação
 "copi:COPI_0001022": "função de distribuir",  # função de distribuição
 "copi:COPI_0001021": "função de separar",  # função de separação
 "copi:COPI_0001073": "função de dividir",  # função de divisão
 "copi:COPI_0001074": "função de extrair",  # função de extração
 "copi:COPI_0001075": "função de remover",  # função de remoção
 "copi:COPI_0001014": "função de canalizar",  # função de canalização
 "copi:COPI_0001024": "função de exportar",  # função de exportação
 "copi:COPI_0001026": "função de guiar",  # função de guia
 "copi:COPI_0001080": "função de permitir grau de liberdade",  # função de permissão de grau de liberdade
 "copi:COPI_0001079": "função de rotacionar",  # função de rotação
 "copi:COPI_0001078": "função de transladar",  # função de translação
 "copi:COPI_0001023": "função de importar",  # função de importação
 "copi:COPI_0001025": "função de transferir",  # função de transferência
 "copi:COPI_0001077": "função de transmitir",  # função de transmissão
 "copi:COPI_0001076": "função de transportar",  # função de transporte
 "copi:COPI_0001015": "função de conectar",  # função de conexão
 "copi:COPI_0001027": "função de acoplar",  # função de acoplamento
 "copi:COPI_0001081": "função de unir",  # função de união
 "copi:COPI_0001082": "função de ligar",  # função de ligação
 "copi:COPI_0001028": "função de misturar",  # função de mistura
 "copi:COPI_0001016": "função de controlar magnitude",  # função de controle de magnitude
 "copi:COPI_0001029": "função de atuar",  # função de atuação
 "copi:COPI_0001031": "função de mudar",  # função de mudança
 "copi:COPI_0001088": "função de condicionar",  # função de condicionamento
 "copi:COPI_0001086": "função de decrementar",  # função de decremento
 "copi:COPI_0001085": "função de incrementar",  # função de incremento
 "copi:COPI_0001087": "função de conformar",  # função de conformação
 "copi:COPI_0001030": "função de regular",  # função de regulação
 "copi:COPI_0001084": "função de diminuir",  # função de diminuição
 "copi:COPI_0001083": "função de aumentar",  # função de aumento
 "copi:COPI_0001032": "função de interromper",  # função de interrupção
 "copi:COPI_0001090": "função de inibir",  # função de inibição
 "copi:COPI_0001089": "função de impedir",  # função de impedimento
 "copi:COPI_0001017": "função de converter",  # função de conversão
 "copi:COPI_0001018": "função de prover",  # função de provisão
 "copi:COPI_0001033": "função de armazenar",  # função de armazenamento
 "copi:COPI_0001092": "função de coletar",  # função de coleta
 "copi:COPI_0001091": "função de conter",  # função de contenção
 "copi:COPI_0001034": "função de suprir",  # função de suprimento
 "copi:COPI_0001019": "função de sinalizar",  # função de sinalização
 "copi:COPI_0001036": "função de indicar",  # função de indicação
 "copi:COPI_0001096": "função de exibir",  # função de exibição
 "copi:COPI_0001095": "função de rastrear",  # função de rastreamento
 "copi:COPI_0001037": "função de processar sinal",  # função de processamento de sinal
 "copi:COPI_0001035": "função de sensoriar",  # função de sensoriamento
 "copi:COPI_0001093": "função de detectar",  # função de detecção
 "copi:COPI_0001094": "função de medir",  # função de medição
 "copi:COPI_0001020": "função de suportar",  # função de suporte
 "copi:COPI_0001040": "função de posicionar",  # função de posicionamento
 "copi:COPI_0001039": "função de fixar",  # função de fixação
 "copi:COPI_0001038": "função de estabilizar",  # função de estabilização
}
PT_INFINITIVE_USED = set()

from pt_infinitive import NOUN_TO_INFINITIVE   # round 3, step 2: the texts generated from these labels read this table

def cls(key, en, pt, supers=(), equiv=None, nld=None, sfd=None, note=None, adapted=None, primitive=True, source="ODR-024", close=None, related=None, extra=(), fb=None):
    iri = ids.get(key) or nid(key)
    if iri in PT_INFINITIVE:
        assert NOUN_TO_INFINITIVE.get(pt) == PT_INFINITIVE[iri], (iri, pt, PT_INFINITIVE[iri])
        PT_INFINITIVE_USED.add(iri); pt = PT_INFINITIVE[iri]
    w(f"{iri} a owl:Class ;")
    w(f'    rdfs:label "{esc(en)}"@en , "{esc(pt)}"@pt-br ;')
    for s in supers: w(f"    rdfs:subClassOf {s} ;")
    if equiv: w(f"    owl:equivalentClass {equiv} ;")
    if close: w(f"    skos:closeMatch {close} ;")
    if fb: w(f'    {FBTERM} "{fb}" ;')
    corr = CORR.get(fb, [])
    if corr:
        CORR_USED.add(fb)
        w("    skos:altLabel " + " , ".join(f'"{esc(c)}"@en' for c in corr) + " ;")
    if related: w(f"    skos:relatedMatch {related} ;")
    for e in extra: w(f"    {e} ;")
    annotate(key, en, nld=nld, sfd=sfd, note=note, adapted=adapted, primitive=primitive, source=source)
    OUT[-1] = OUT[-1].rstrip(" ;") + " ."
    for c in corr:
        w(f'[] a owl:Axiom ; owl:annotatedSource {iri} ; owl:annotatedProperty skos:altLabel ; '
          f'owl:annotatedTarget "{esc(c)}"@en ; dcterms:source "{esc(CORR_SOURCE)}" .')
    w()
    return iri

def restr(prop, kind, filler): return f"[ a owl:Restriction ; owl:onProperty {prop} ; owl:{kind} {filler} ]"
def inter(*xs): return "[ owl:intersectionOf ( " + " ".join(xs) + " ) ]"
def union(*xs): return "[ owl:unionOf ( " + " ".join(xs) + " ) ]"
SOME="someValuesFrom"; ONLY="allValuesFrom"

# ---------------------------------------------------------------- header
w(PREFIXES)
w(f"""copi:copi-core a owl:Ontology ;
    owl:versionIRI <https://www.inf.ufrgs.br/ontologies/copi/releases/2026-11-04/copi-core> ;
    owl:imports <http://purl.obolibrary.org/obo/bfo/2020/bfo.owl> , <https://spec.industrialontologies.org/ontology/core/Core/> ;
    rdfs:label "COPI core (v2)"@en , "COPI núcleo (v2)"@pt-br ;
    dcterms:title "{esc(HEADER['title_en'])}"@en , "{esc(HEADER['title_pt'])}"@pt-br ;
    rdfs:comment "{esc(HEADER['comment_en'])}"@en , "{esc(HEADER['comment_pt'])}"@pt-br ;
    iof-av:usageNote "{esc(HEADER['usage_en'])}"@en , "{esc(HEADER['usage_pt'])}"@pt-br ;
    iof-av:maturity <https://spec.industrialontologies.org/ontology/individual/Provisional> ;
    dcterms:creator "Nicolau Oyhenard dos Santos" , "Mara Abel" ;
    dcterms:publisher "Institute of Informatics, Federal University of Rio Grande do Sul (UFRGS)"@en , "Instituto de Informática, Universidade Federal do Rio Grande do Sul (UFRGS)"@pt-br ;
    dcterms:license <https://creativecommons.org/licenses/by/4.0/> ;
    dcterms:rights "Copyright (c) 2026 Universidade Federal do Rio Grande do Sul (UFRGS). Released under CC BY 4.0." ;
    dcterms:created "2026-11-03"^^xsd:date ;
    dcterms:modified "2026-11-17"^^xsd:date ;
    rdfs:seeAlso <https://www.inf.ufrgs.br/ontologies/copi> , <https://github.com/INF-UFRGS-Ontologies/COPI> ;
    owl:versionInfo "{esc(HEADER['versionInfo'])}" ;
""")
for sr in HEADER["sources"]: w(f'    dcterms:source "{esc(sr)}" ;')
OUT[-1] = OUT[-1].rstrip(" ;") + " .\n"

# ---------------------------------------------------------------- object properties kept from v1 (annotations copied from copi-core.ttl v1, ODR-011 §4)
w("""copi:COPI_0000002 a owl:ObjectProperty ;
    rdfs:label "functionally participates in"@en , "participa funcionalmente em"@pt-br ;
    rdfs:domain iof-constr:MaterialArtifact ;
    rdfs:range obo:BFO_0000015 ;
    rdfs:subPropertyOf obo:BFO_0000056 ;
    owl:propertyChainAxiom ( iof-constr:hasFunction obo:BFO_0000054 ) ;
    iof-av:naturalLanguageDefinition "The sub-property of bfo:participatesIn (BFO_0000056) entailed exclusively by the chain iof-constr:hasFunction ∘ obo:BFO_0000054: a material artifact functionally participates in every process that realizes one of its designed functions."@en , "A sub-propriedade de bfo:participatesIn (BFO_0000056) entailada exclusivamente pela cadeia iof-constr:hasFunction ∘ obo:BFO_0000054: um artefato material participa funcionalmente em todo processo que realiza uma de suas funções projetadas."@pt-br ;
    rdfs:comment "The sub-property of bfo:participatesIn (BFO_0000056) entailed exclusively by the chain iof-constr:hasFunction ∘ obo:BFO_0000054: a material artifact functionally participates in every process that realizes one of its designed functions."@en , "A sub-propriedade de bfo:participatesIn (BFO_0000056) entailada exclusivamente pela cadeia iof-constr:hasFunction ∘ obo:BFO_0000054: um artefato material participa funcionalmente em todo processo que realiza uma de suas funções projetadas."@pt-br ;
    iof-av:semiFormalNaturalLanguageDefinition "x 'functionally participates in' y if and only if there exists a function f such that x 'has function' f and f 'has realization' y"@en , "x 'participa funcionalmente em' y se e somente se existe uma função f tal que x 'tem função' f e f 'tem realização' y"@pt-br ;
    iof-av:firstOrderLogicDefinition "∀x∀y (functionallyParticipatesIn(x,y) ↔ ∃f(hasFunction(x,f) ∧ hasRealization(f,y)))"@en ;
    skos:example "A pump functionally participates in the pumping process that realizes its pumping function; the downstream pipe does not, although the same liquid flows through it."@en , "Uma bomba participa funcionalmente no processo de bombeamento que realiza sua função de bombeamento; o tubo a jusante não, embora o mesmo líquido escoe por ele."@pt-br ;
    iof-av:explanatoryNote "Distinguishes function-mediated from general participation: obo:BFO_0000056 (participates in) holds whenever a continuant takes part in any process for any reason; this property is entailed only via the chain hasFunction ∘ has realization. In v2 the flows of the realizing process are its occurrent parts; the artifact's participation in them is derived, not asserted."@en , "Distingue a participação mediada por função da participação geral: obo:BFO_0000056 (participa em) vale sempre que um continuante toma parte em algum processo por qualquer razão; esta propriedade é entailada apenas pela cadeia tem função ∘ tem realização. No v2 os fluxos do processo realizador são suas partes ocorrentes; a participação do artefato neles é derivada, não assertada."@pt-br ;
    dcterms:source "ODR-011 §4" ;
    rdfs:isDefinedBy copi:copi-core ;
    iof-av:isPrimitive false .

copi:COPI_0000805 a owl:ObjectProperty ;
    rdfs:label "has functional participant"@en , "tem participante funcional"@pt-br ;
    rdfs:domain obo:BFO_0000015 ;
    rdfs:range iof-constr:MaterialArtifact ;
    rdfs:subPropertyOf obo:BFO_0000057 ;
    owl:inverseOf copi:COPI_0000002 ;
    iof-av:naturalLanguageDefinition "The inverse of 'functionally participates in': a process p has functional participant x if and only if x functionally participates in p."@en , "A inversa de 'participa funcionalmente em': um processo p tem participante funcional x se e somente se x participa funcionalmente em p."@pt-br ;
    rdfs:comment "The inverse of copi:COPI_0000002 (functionally participates in): a process has as functional participant every material artifact that bears a designed function realized in that process."@en , "A inversa de copi:COPI_0000002 (participa funcionalmente em): um processo tem como participante funcional todo artefato material que porta uma função projetada realizada nesse processo."@pt-br ;
    iof-av:semiFormalNaturalLanguageDefinition "p 'has functional participant' x if and only if x 'functionally participates in' p"@en , "p 'tem participante funcional' x se e somente se x 'participa funcionalmente em' p"@pt-br ;
    iof-av:firstOrderLogicDefinition "∀p∀x (hasFunctionalParticipant(p,x) ↔ functionallyParticipatesIn(x,p))"@en ;
    skos:example "The pumping process has as functional participant the pump, not the liquid (which is an inflow participant)."@en , "O processo de bombeamento tem como participante funcional a bomba, não o líquido (que é participante de fluxo de entrada)."@pt-br ;
    iof-av:explanatoryNote "Inverse kept for query convenience (CQ24–26 ask from the process side). Sub-property of has participant (BFO_0000057)."@en , "Inversa mantida por conveniência de consulta (as CQ24–26 perguntam do lado do processo). Subpropriedade de tem participante (BFO_0000057)."@pt-br ;
    dcterms:source "ODR-011 §4" ;
    rdfs:isDefinedBy copi:copi-core ;
    iof-av:isPrimitive false .
""")

# ---------------------------------------------------------------- flows (declared first: the root restriction uses them)
FLOW = nid("Flow"); MFLOW=nid("MaterialFlow"); EFLOW=nid("EnergyFlow"); SFLOW=nid("SignalFlow")
HAS_INFLOW=nid("hasInflow"); HAS_OUTFLOW=nid("hasOutflow"); HAS_INP=nid("hasInflowParticipant"); HAS_OUTP=nid("hasOutflowParticipant")
ENERGY=nid("Energy"); EDEC=nid("EnergyDecrease"); EINC=nid("EnergyIncrease")
SBEARER=nid("SignalBearer")

for key,p,en,pt,note in [
  ("hasInflow",HAS_INFLOW,"has inflow","tem fluxo de entrada","flow, occurrent part of the process that realizes a function, that crosses an interface of the bearer inwards"),
  ("hasOutflow",HAS_OUTFLOW,"has outflow","tem fluxo de saída","flow, occurrent part of the process that realizes a function, that crosses an interface of the bearer outwards")]:
    w(f"""{p} a owl:ObjectProperty ;
    rdfs:label "{en}"@en , "{pt}"@pt-br ;
    rdfs:subPropertyOf {HAS_PART_OCC} ;
    rdfs:domain {PROCESS} ;
    rdfs:range {FLOW} ;""")
    annotate(key, en, nld=note, is_class=False)
    w("    iof-av:isPrimitive true .\n")
for key,p,chain,en,pt,rel in [
  ("hasInflowParticipant",HAS_INP,HAS_INFLOW,"has inflow participant","tem participante de fluxo de entrada","iof-constr:hasInput"),
  ("hasOutflowParticipant",HAS_OUTP,HAS_OUTFLOW,"has outflow participant","tem participante de fluxo de saída","iof-constr:hasOutput")]:
    w(f"""{p} a owl:ObjectProperty ;
    rdfs:label "{en}"@en , "{pt}"@pt-br ;
    owl:propertyChainAxiom ( {chain} {HAS_PARTICIPANT} ) ;
    skos:relatedMatch {rel} ;""")
    annotate(key, en, note=f"Chain {chain} ∘ has participant. Declared as a COPI property because the chain into {rel} is not regular in OWL 2 DL given {rel} ⊑ has participant (IOF Core 202603); for the same reason this property is NOT declared a sub-property of has participant (that would close the cycle hasParticipant ≺ this ≺ hasParticipant, as HermiT reports). The export materializes {rel} and has participant from this property by SPARQL CONSTRUCT.", primitive=False, is_class=False)
    w("    iof-av:isPrimitive false .\n")

cls("Flow","flow","fluxo", supers=[PROCESS, restr(HAS_PARTICIPANT,SOME,MATENT)],
    nld="process in which some material entity crosses one interface of an artifact or engineered system, carrying with it some material, energy or information content",
    note="One flow per interface crossing. What happens inside the artifact (transformation, mixing, separation) is not a flow but another occurrent part of the process that realizes the function. The same flow may be an outflow of one artifact's process and an inflow of the next one's: it is the crossing of the interface they share. The Functional Basis leaves open whether a flow is the operand or its change over time; COPI takes the occurrent reading for the reasons recorded in ODR-024.",
    adapted="Functional Basis: operation on flows of material, energy and signal (Stone & Wood 2000; Hirtz et al. 2002); formalization in Borgo, Carrara, Garbacz & Vermaas (2011)", fb="Flow")
cls("MaterialFlow","material flow","fluxo de material", supers=[FLOW, restr(HAS_PARTICIPANT,SOME,union(PORTION_FLUID,PORTION_SOLID,PORTION_MIXTURE,OBJECT))],
    nld="flow whose participant is a portion of fluid, a portion of solid, a portion of mixture or an object: the material itself is what crosses the interface",
    note="A process stream (OntoCAPE Stream, ISO 15926 Stream, CFIHOS) is a material flow in steady state at a given interface.",
    close="iof-constr:MaterialLocationChangeProcess", fb="Flow/Material")
cls("EnergyFlow","energy flow","fluxo de energia", supers=[FLOW, restr(HAS_PART_OCC,SOME,EDEC), restr(HAS_PART_OCC,SOME,EINC)],
    nld="flow that is an energy transfer across the interface: a decrease of some energy quality in the bearer on one side causally related to an increase of an energy quality of the same kind in the bearer on the other side",
    note="Energy transformation (different kinds, same bearer) is not a flow; see energy transformation. No participant restriction 'bearer of some energy' is stated because every material entity satisfies it; what distinguishes an energy flow is its decrease/increase parts.",
    adapted="MENO (Stappel & Neuhaus, FOIS 2024): energy transfer", close="meno:MENO_01002", fb="Flow/Energy")
cls("SignalFlow","signal flow","fluxo de sinal", supers=[FLOW, union(restr(CONCRETIZES,SOME,ICE), restr(HAS_PARTICIPANT,SOME,inter(SBEARER, restr(BEARER_OF,SOME,restr(CONCRETIZES,SOME,ICE)))))],
    nld="flow that concretizes an information content entity, directly (BFO 2020 admits a process as concretizer) or through a quality of its signal bearer, and transmits it between artifacts",
    note="The short form (the flow concretizes the content) answers whether a signal exists; the long form (a quality of the bearer concretizes it) answers through which bearer it passed.",
    adapted="IAO/CCO: content concretized in a bearer; BFO 2020 concretizes (BFO_0000059)", fb="Flow/Signal")
w("# flows are not disjoint: a pressurized liquid stream is a material flow and an energy flow (carrier flow, Nagel et al. 2007)\n")

# ---------------------------------------------------------------- function root and the eight primaries
ROOT = cls("FlowOperatingFunction","flow-operating function","função sobre fluxo",
    supers=[DF, restr(REALIZED_IN,ONLY, inter(PROCESS, union(restr(HAS_INFLOW,SOME,FLOW), restr(HAS_OUTFLOW,SOME,FLOW))))],
    nld="designed function of an artifact or engineered system that consists in performing an operation on a flow of material, energy or signal that crosses the bearer's boundary",
    sfd="every instance of 'flow-operating function' is an instance of 'designed function' that is 'realized in' only processes that have as occurrent part some 'flow' crossing the bearer's boundary inwards or outwards",
    note="The Functional Basis (Hirtz et al. 2002) does not name this root: it judges a function term 'based on whether or not it describes an operation that a product or device carries out on a flow', and calls the eight primaries 'function classes'. iof:DesignedFunction is wider (it covers intended functions that operate on no flow, e.g. the identifying function of a tag plate); this class is where the Functional Basis assumption lives. The lineage is Pahl & Beitz's generally valid functions.",
    adapted="Hirtz, Stone, McAdams, Szykman & Wood (2002), Research in Engineering Design 13(2); Stone & Wood (2000), J. Mech. Des. 122(4); Borgo, Carrara, Garbacz & Vermaas (2011), JCISE 11(3)", fb="Function")

PRIM = {}
prim_defs = [
 ("Branching","branching function","função de ramificação","Branch","function to cause a flow to no longer be joined or mixed, or to be distributed", ["Separating","Distributing"]),
 ("Channelling","channelling function","função de canalização","Channel","function to cause a flow to move from one location to another", ["Importing","Exporting","Transferring","Guiding"]),
 ("Connecting","connecting function","função de conexão","Connect","function to bring two or more flows together", ["Coupling","Mixing"]),
 ("MagnitudeControl","magnitude control function","função de controle de magnitude","Control magnitude","function to alter or govern the size or amplitude of a flow", ["Actuating","Regulating","Changing","Stopping"]),
 ("Conversion","conversion function","função de conversão","Convert","function to change a flow from one form to another", []),
 ("Provision","provision function","função de provisão","Provision","function to accumulate or provide a flow", ["Storing","Supplying"]),
 ("Signalling","signalling function","função de sinalização","Signal","function to provide information on a flow: to sense, indicate or process a signal", ["Sensing","Indicating","Processing"]),
 ("Support","support function","função de suporte","Support","function to firmly fix a flow (an object) into a defined location, or secure or position it", ["Stabilizing","Securing","Positioning"]),
]
sec_nld = {
 "Separating":("separating function","função de separação","Separate","function to isolate a flow into distinct components; tertiary: divide, extract, remove"),
 "Distributing":("distributing function","função de distribuição","Distribute","function to cause a flow to break up and spread over an area"),
 "Importing":("importing function","função de importação","Import","function to bring a flow in from outside the system boundary"),
 "Exporting":("exporting function","função de exportação","Export","function to send a flow out across the system boundary"),
 "Transferring":("transferring function","função de transferência","Transfer","function to shift or convey a flow from one place to another; tertiary: transport, transmit"),
 "Guiding":("guiding function","função de guia","Guide","function to direct the course of a flow along a specific path; tertiary: translate, rotate, allow degree of freedom"),
 "Coupling":("coupling function","função de acoplamento","Couple","function to join or bring together flows; tertiary: join, link"),
 "Mixing":("mixing function","função de mistura","Mix","function to combine two flows into a single, uniform homogeneous mass"),
 "Actuating":("actuating function","função de atuação","Actuate","function to commence the flow of energy, signal or material in response to an imported control signal"),
 "Regulating":("regulating function","função de regulação","Regulate","function to adjust a flow in response to a control signal; tertiary: increase, decrease"),
 "Changing":("changing function","função de mudança","Change","function to adjust a flow in a predetermined and fixed manner; tertiary: increment, decrement, shape, condition"),
 "Stopping":("stopping function","função de interrupção","Stop","function to cease, or prevent, the transfer of a flow; tertiary: prevent, inhibit"),
 "Storing":("storing function","função de armazenamento","Store","function to accumulate a flow; tertiary: contain, collect"),
 "Supplying":("supplying function","função de suprimento","Supply","function to provide a flow from storage"),
 "Sensing":("sensing function","função de sensoriamento","Sense","function to perceive, or become aware of, a flow; tertiary: detect, measure"),
 "Indicating":("indicating function","função de indicação","Indicate","function to make something known to the user about a flow; tertiary: track, display"),
 "Processing":("processing function","função de processamento de sinal","Process","function to submit a signal to a particular treatment or method having a set number of operations or steps"),
 "Stabilizing":("stabilizing function","função de estabilização","Stabilize","function to prevent an object from changing course or location"),
 "Securing":("securing function","função de fixação","Secure","function to firmly fix an object to a location"),
 "Positioning":("positioning function","função de posicionamento","Position","function to place an object into a specific location or orientation"),
}
for key,en,pt,fb,nld,secs in prim_defs:
    PRIM[key] = cls(key+"Function", en, pt, supers=[ROOT], nld=nld,
        note=f"Primary class '{fb}' of the Functional Basis. Disjoint from the other seven primaries; its secondaries are aspects, not alternatives, and are not declared disjoint.",
        adapted=f"Hirtz et al. (2002), Appendix B, class '{fb}'", fb=f"Function/{fb}")
for key,en,pt,fb,nld,secs in prim_defs:
    for sk in secs:
        sen,spt,sfb,snld = sec_nld[sk]
        cls(sk+"Function", sen, spt, supers=[PRIM[key]], nld=snld, adapted=f"Hirtz et al. (2002), Appendix B, secondary '{sfb}' under '{fb}'", fb=f"Function/{fb}/{sfb}",
            note="Its tertiary terms, where the Functional Basis has them, are subclasses of this class. A term function is asserted at the tertiary only when its definition states that term.")
w("[] a owl:AllDisjointClasses ;\n    owl:members ( " + " ".join(PRIM[k] for k,*_ in prim_defs) + " ) .\n")

# ConversionFunction: internal transformation
TRANSF = nid("Transformation")
w(f"{PRIM['Conversion']} rdfs:subClassOf {restr(REALIZED_IN,ONLY, inter(PROCESS, restr(HAS_PART_OCC,SOME,TRANSF)))} .\n")

# ---------------------------------------------------------------- energy
cls("Energy","energy","energia", supers=[QUALITY, restr(INHERES_IN,SOME,MATENT)],
    nld="quality of a material entity whose magnitude can decrease in its bearer as a causally related quality of the same kind increases in another bearer (transfer), or as a quality of a different kind increases in the same bearer (transformation)",
    note="As a specifically dependent continuant, an energy quality never migrates between bearers; 'transfer' is the pair decrease-here/increase-there (MENO). Kinds follow the Functional Basis flow taxonomy used in the COPI coverage; MENO is aligned, not imported (its IRIs are raw GitHub URLs, it imports BFO 2.0, and it lacks mechanical, hydraulic and pneumatic energy).",
    adapted="MENO (Stappel & Neuhaus, FOIS 2024): energy ⊑ bfo:quality, quality of some material entity; OEO (Stappel et al., JOWO 2022)", close="meno:MENO_01001")
for key,en,pt,note,close,related in [
 ("MechanicalEnergy","mechanical energy","energia mecânica","kinetic plus potential energy of a body or shaft; broader than MENO kinetic energy",None,"meno:MENO_01007"),
 ("HydraulicEnergy","hydraulic energy","energia hidráulica","Functional Basis carrier-based kind: pressure-volume energy of a liquid; an engineering distinction by bearer, not a physical kind. No MENO counterpart.",None,None),
 ("PneumaticEnergy","pneumatic energy","energia pneumática","as hydraulic energy, for a gas",None,None),
 ("ThermalEnergy","thermal energy","energia térmica",None,"meno:MENO_01011",None),
 ("ElectricalEnergy","electrical energy","energia elétrica",None,"meno:MENO_01006",None),
 ("ChemicalEnergy","chemical energy","energia química",None,"meno:MENO_01005",None),
 ("ElectromagneticEnergy","electromagnetic energy","energia eletromagnética","radiative energy in MENO",None,"meno:MENO_01009")]:
    cls(key,en,pt,supers=[ENERGY], nld=f"{en} as a kind of energy quality of its bearer, in the sense of the Functional Basis flow taxonomy", note=note, close=close, related=related, adapted="Hirtz et al. (2002), Table 3 (energy flows)", fb="Flow/Energy/"+key[:-len("Energy")])
cls("EnergyDecrease","energy decrease","decréscimo de energia", supers=[PROCESS, restr(NEG_REG,SOME,ENERGY)],
    nld="process that negatively regulates an energy quality of its bearer", adapted="MENO: energy decrease (quality decrease)", close="meno:MENO_01013")
cls("EnergyIncrease","energy increase","acréscimo de energia", supers=[PROCESS, restr(POS_REG,SOME,ENERGY)],
    nld="process that positively regulates an energy quality of its bearer", adapted="MENO: energy increase (quality increase)", close="meno:MENO_01014")
cls("Transformation","transformation","transformação", supers=[PROCESS],
    nld="process, occurrent part of the realization of a conversion function, in which the form of the operand changes inside the artifact: the kind of energy borne, the phase, or the chemical composition",
    note="Does not cross an interface; therefore not a flow. It is the formal mark of ConversionFunction, which is otherwise indistinguishable from channelling/transferring.")
cls("EnergyTransformation","energy transformation","transformação de energia", supers=[TRANSF, restr(HAS_PART_OCC,SOME,EDEC), restr(HAS_PART_OCC,SOME,EINC)],
    nld="transformation in which an energy quality of one kind decreases and, causally related, an energy quality of a different kind increases in the same bearer",
    adapted="MENO: energy transformation", close="meno:MENO_01003")
cls("MaterialTransformation","material transformation","transformação de material", supers=[TRANSF],
    nld="transformation in which the phase or the chemical composition of the material operand changes inside the artifact")

# ---------------------------------------------------------------- signal
cls("SignalBearer","signal bearer","portador de sinal", supers=[MATENT],
    nld="material entity (a current loop, a cable, a pneumatic line, a network segment) some quality of which, or some signal flow through which, concretizes an information content entity transmitted between artifacts",
    note="IOF Core 202603 has no information-bearer class; this is COPI's. The bearer answers 'through which cable'; the content answers 'about what'.",
    adapted="IAO material information bearer; CCO information bearing entity")
cls("MeasurementContent","measurement content","conteúdo de medição", supers=[DESC_ICE, restr(DESCRIBES,SOME,QUALITY), restr(HASVALEXP,SOME,MVE)],
    nld="descriptive information content entity, produced by continuous sensing, that describes a quality of the observed entity and has a measured value expression",
    note="Sibling, not equivalent, of iof:MeasurementInformationContentEntity: the IOF class requires being the output of some (planned) MeasurementProcess, which continuous sensing is not. Same describes / value-expression pattern.",
    close="iof-constr:MeasurementInformationContentEntity")
cls("ControlContent","control content","conteúdo de controle", supers=[DIR_ICE, restr(PRESCRIBES,SOME,QUALITY)],
    nld="directive information content entity that prescribes a quality of the actuated artifact (a valve opening, a pump speed)",
    note="Interlock and trip contents are control contents.", fb="Flow/Signal/Control")
cls("StatusContent","status content","conteúdo de estado", supers=[DESC_ICE, restr(DESCRIBES,SOME,QUALITY)],
    nld="descriptive information content entity whose content is discrete: that a quality has crossed a limit (high level, flame detected) or the condition of an artifact (pump running)",
    note="Alarms are status contents with reference to a limit. Switches and detectors produce status content.", fb="Flow/Signal/Status")

# ---------------------------------------------------------------- genus-level functions (COPI refinements of FB classes) and the nine device genera
GEN = {}
genus_fns = [
 ("FluidMachineFunction","fluid machine function","função de máquina de fluxo",PRIM["Conversion"],
  "conversion function realized in a process with an inflow of mechanical energy, an internal energy transformation, and an outflow that is both a material flow and an energy flow of hydraulic or pneumatic energy (a carrier flow)",
  [restr(REALIZED_IN,ONLY, inter(PROCESS, restr(HAS_OUTFLOW,SOME,inter(MFLOW,EFLOW))))]),
 ("HeatTransferFunction","heat transfer function","função de transferência de calor","Transferring",
  "transferring function realized in a process with two material inflows and two material outflows, one pair carrying a thermal energy decrease and the other a thermal energy increase, and no transformation",
  # spec §2.2 exchanger template; this genus is the function of every heat exchanger type (the enriched
  # HeatTransferFunction COPI_0000068 is merged into it, 2026-11-04: constructive types keep the genus function)
  [restr(REALIZED_IN,ONLY, inter(PROCESS,
      restr(HAS_INFLOW,SOME, inter(MFLOW,EFLOW, restr(HAS_PART_OCC,SOME, inter(EDEC, restr(NEG_REG,SOME,ids["ThermalEnergy"]))))),
      restr(HAS_OUTFLOW,SOME, inter(MFLOW,EFLOW, restr(HAS_PART_OCC,SOME, inter(EINC, restr(POS_REG,SOME,ids["ThermalEnergy"])))))))]),
 ("MassTransferFunction","mass transfer function","função de transferência de massa","Separating",
  "separating function that isolates a component of a fluid mixture by transferring it to another phase (extract)", []),
 ("MechanicalSeparationFunction","mechanical separation function","função de separação mecânica","Separating",
  "separating function that isolates phases or particles of a mixture by mechanical means", []),
 ("ChemicalReactionFunction","chemical reaction function","função de reação química",PRIM["Conversion"],
  "conversion function whose internal transformation changes the chemical composition of the material operand", []),
 ("PhaseChangeFunction","phase change function","função de mudança de fase",PRIM["Conversion"],
  "conversion function whose internal transformation changes the phase of the material operand", []),
]
for key,en,pt,parent,nld,extra_supers in genus_fns:
    p = parent if parent.startswith("copi:") else ids[parent+"Function"]
    GEN[key]=cls(key,en,pt,supers=[p]+extra_supers, nld=nld, note="Genus-level function of COPI: the parent of the term functions (e.g. pumping function) of one artifact genus. Refines a Functional Basis class; not itself in the Functional Basis.", source="ODR-025")

# re-parenting of existing vocab functions (asserted here; copi-vocab keeps their declarations)
w(f"{CONTAINMENT_FN} rdfs:subClassOf {ids['StoringFunction']} .    # material storing function (formerly 'containment function') ⊑ storing, not ⊑ containing: in copi-vocab it gathers storing, containing and collecting of material")
w(f"{FLOWCTRL_FN} rdfs:subClassOf {ids['MagnitudeControlFunction']} .    # flow control function ⊑ magnitude control: it covers regulating (control valves) AND stopping (block valves); the secondary is the term's (2026-11-04)")
w("# copi:COPI_0000027 (process-controlled flow function) is no longer asserted under regulating (2026-11-17): every control valve bears it, and the on-off control valve actuates and stops but does not regulate (Hirtz: Regulate adjusts a flow in response to a control signal). It keeps magnitude control through flow control function. What control valves share is the control signal, asserted on the realization process:")
w(f"copi:COPI_0000033 rdfs:subClassOf {restr(HAS_INFLOW,SOME, inter(SFLOW, restr(CONCRETIZES,SOME,ids['ControlContent'])))} .   # process-controlled flow process: receives a signal flow that carries control content")
w(f"{INDICATION_FN} rdfs:subClassOf {ids['IndicatingFunction']} .  # indication function ⊑ indicating")
w(f"{INSTR_FN} rdfs:subClassOf {ids['SensingFunction']} .          # instrumentation function ⊑ sensing (ODR-023, reading A; its allValuesFrom MeasurementProcess is removed in copi-vocab)")
w(f"{SIGTX_FN} rdfs:subClassOf {ids['ProcessingFunction']} .   # signal transmission function ⊑ processing (2026-11-18): a transmitter converts the signal of a sensing element, internal or external; sensing holds only when the element is internal. Both are under Signal, so no primary is crossed. In copi-vocab it no longer sits under instrumentation function")
w(f"{RELIEF_FN} rdfs:subClassOf {ids['RegulatingFunction']} .      # safety relief function ⊑ regulating (decrease)")
# the vocab realization processes of the transmitter functions (COPI_0000035/36, now ⊑ bfo:Process) get their
# signal outflow here, so that 'pressure transmission function' (COPI_0000031) reaches MeasurementInstrument
# through the vocab IRIs the iri-map aliases the enriched terms to (finding of 4/11: the export's own process
# with the signal flow got a fresh IRI nobody references)
w(f"copi:COPI_0000035 rdfs:subClassOf {restr(HAS_OUTFLOW,SOME,SFLOW)} .   # signal transmission process: emits a signal flow")
w(f"copi:COPI_0000036 rdfs:subClassOf copi:COPI_0000035 , {restr(HAS_OUTFLOW,SOME, inter(SFLOW, restr(CONCRETIZES,SOME,ids['MeasurementContent'])))} .   # pressure measurement and transmission process: the signal carries measurement content")
w()

devices = [
 ("copi:COPI_0000016","momentum-transfer device","dispositivo de transferência de quantidade de movimento",GEN["FluidMachineFunction"],"Pumps, compressors, fans, turbines: the fluid-machine genus."),
 ("copi:COPI_0000017","heat-transfer device","dispositivo de transferência de calor",GEN["HeatTransferFunction"],None),
 ("copi:COPI_0000018","mass-transfer device","dispositivo de transferência de massa",GEN["MassTransferFunction"],None),
 ("copi:COPI_0000019","mechanical-separation device","dispositivo de separação mecânica",GEN["MechanicalSeparationFunction"],None),
 ("copi:COPI_0000020","chemical reactor","reator químico",GEN["ChemicalReactionFunction"],None),
 ("copi:COPI_0000021","phase-change device","dispositivo de mudança de fase",GEN["PhaseChangeFunction"],None),
 ("copi:COPI_0000022","containment device","dispositivo de contenção",CONTAINMENT_FN,None),
 ("copi:COPI_0000023","flow-control device","dispositivo de controle de fluxo",FLOWCTRL_FN,None),
]
for iri,en,pt,fn,note in devices:
    ids[iri]=iri
    cls(iri,en,pt,supers=[MA], equiv=inter(MA, restr(BEARER_OF,SOME,fn)), primitive=False, source="ODR-025",
        nld=f"material artifact that bears a {en.replace(' device','').replace('-',' ')} function",
        note=(note or "")+" Defined class: redefinition of the FOMI 2026 category over its genus-level function instead of its operation; keeps its IRI. Partitions (AllDisjointClasses) among its species are declared where the qualifier is exclusive (e.g. pump × compressor).")
ids[INSTRUMENT]=INSTRUMENT
cls(INSTRUMENT,"instrument","instrumento", supers=[MA], equiv=inter(MA, restr(BEARER_OF,SOME,PRIM["Signalling"])), primitive=False, source="ODR-023 (reading A)",
    nld="material artifact that bears a signalling function: sensing, indicating or processing a signal",
    note="ISA 5.1: instruments include primary elements, indicators, controllers, final control elements and switches. Measurement instruments are those whose signal outflow carries measurement content.")
ids[MEAS_INSTR]=MEAS_INSTR
cls(MEAS_INSTR,"measurement instrument","instrumento de medição", supers=[INSTRUMENT],
    equiv=inter(MA, restr(BEARER_OF,SOME, inter(PRIM['Signalling'], restr(REALIZED_IN,SOME, restr(HAS_OUTFLOW,SOME, inter(SFLOW, restr(CONCRETIZES,SOME,ids['MeasurementContent']))))))),
    primitive=False, source="ODR-023 (reading A)",
    nld="instrument that bears a signalling function realized in a process whose outflow is a signal flow concretizing measurement content",
    note="MeasurementInstrument ⊑ Instrument is now inferred in the direction ISA 5.1 and ISO 15926 read it. Its realization is a bfo:Process, not iof:MeasurementProcess (planned): continuous sensing is not a planned measurement. Since 2026-11-18 the function is any signalling function, not only a sensing one: a transmitter processes the signal of a sensing element that may be outside it, and is a measurement instrument by the content of the signal it emits. An indicator whose process emits measurement content is one too; a controller (control content) and a switch (status content) are not.")

# ---------------------------------------------------------------- operations as defined classes (keep FOMI IRIs)
# Author's decision of 2026-12-07 (candidate corrections, round 2, step 5b): the release build no longer imports
# copi-core.ttl, so copi:COPI_0000001 'operation' is declared here too, with the IRI, labels, definition and
# annotations it has in copi-core.ttl (copied verbatim below), under iof:PlannedProcess; the eight operation
# categories 0000003-0000010 stay under it, as they are in the build that imports copi-core.ttl.
OPERATION_V1 = """copi:COPI_0000001 a owl:Class ;
    rdfs:label "operation"@en,
        "operação"@pt-br ;
    dcterms:source "ODR-009 Amendment A (2026-06-18): copi:Operation as explicit root universal; genus correction to iof-constr:PlannedProcess" ;
    rdfs:comment "A planned process that an item of process-industry equipment is designed to bring about or take part in; a process-industry unit operation."@en,
        "Um processo planejado que um item de equipamento de indústria de processo é projetado para causar ou do qual é projetado para participar; uma operação unitária de indústria de processo."@pt-br ;
    rdfs:isDefinedBy copi:copi-core ;
    rdfs:subClassOf iof-constr:PlannedProcess ;
    iof-av:firstOrderLogicAxiom "∀x (Operation(x) → PlannedProcess(x))" ;
    iof-av:isPrimitive true ;
    iof-av:naturalLanguageDefinition "A planned process that an item of process-industry equipment is designed to bring about or take part in; a process-industry unit operation."@en,
        "Um processo planejado que um item de equipamento de indústria de processo é projetado para causar ou do qual é projetado para participar; uma operação unitária de indústria de processo."@pt-br ;
    iof-av:primitiveRationale "Root universal for process-industry unit operations in the chemical-engineering tradition (cf. each category's adaptedFrom). Members share a typed participation signature (material inputs/outputs) and differ by transformation effected; no single formal condition differentiates Operation from PlannedProcess in OWL — the differentia is OWL-inexpressible, standard for a BFO primitive. (ODR-009 Amendment A, 2026-06-18)"@en,
        "Universal raiz para operações unitárias de indústria de processo na tradição da engenharia química (cf. adaptedFrom de cada categoria). Os membros compartilham uma assinatura de participação tipada (entradas/saídas materiais) e diferem pela transformação efetuada; nenhuma condição formal única diferencia Operation de PlannedProcess em OWL — a diferença é inexpressível em OWL, padrão para um primitivo BFO. (ODR-009 Emenda A, 2026-06-18)"@pt-br ;
    iof-av:semiFormalNaturalLanguageAxiom "if x is an 'operation' then x is a 'planned process'"@en,
        "se x é uma 'operação' então x é um 'processo planejado'"@pt-br .
"""
w(OPERATION_V1)
ops = [
 ("copi:COPI_0000003","momentum transfer","transferência de quantidade de movimento",GEN["FluidMachineFunction"]),
 ("copi:COPI_0000004","heat transfer","transferência de calor",GEN["HeatTransferFunction"]),
 ("copi:COPI_0000005","mass transfer","transferência de massa",GEN["MassTransferFunction"]),
 ("copi:COPI_0000006","mechanical separation","separação mecânica",GEN["MechanicalSeparationFunction"]),
 ("copi:COPI_0000007","chemical reaction","reação química",GEN["ChemicalReactionFunction"]),
 ("copi:COPI_0000008","phase change","mudança de fase",GEN["PhaseChangeFunction"]),
 ("copi:COPI_0000009","material containment","contenção de material",CONTAINMENT_FN),
 ("copi:COPI_0000010","flow control","controle de fluxo",FLOWCTRL_FN),
]
for iri,en,pt,fn in ops:
    ids[iri]=iri
    cls(iri,en,pt,supers=[PROCESS, "copi:COPI_0000001"], equiv=inter(PROCESS, restr(REALIZES,SOME,fn)), primitive=False, source="ODR-024",
        nld=f"process that realizes a {en} function",
        note="Defined class over the genus-level function. Carries no identity (ODR-011 superseded); copi:Operation ⊑ PlannedProcess (COPI_0000001) is removed; planned-ness is orthogonal (ODR-009).")
for key,en,pt in [("Branching","branching operation","operação de ramificação"),("Channelling","channelling operation","operação de canalização"),("Connecting","connecting operation","operação de conexão"),("MagnitudeControl","magnitude control operation","operação de controle de magnitude"),("Conversion","conversion operation","operação de conversão"),("Provision","provision operation","operação de provisão"),("Signalling","signalling operation","operação de sinalização"),("Support","support operation","operação de suporte")]:
    cls(key+"Operation",en,pt,supers=[PROCESS], equiv=inter(PROCESS, restr(REALIZES,SOME,PRIM[key])), primitive=False, nld=f"process that realizes some {ids[key+'Function']} ({en.replace(' operation','')} function)", note="Defined class by primary verb, for the core CQs (CQ24) and the MENO pattern.")
# leaves kept as subclasses (their term-function definitions come from the enriched export)
for iri,en,pt,parent in [("copi:COPI_0000011","liquid pressure increase","aumento de pressão de líquido","copi:COPI_0000003"),("copi:COPI_0000012","gas pressure increase","aumento de pressão de gás","copi:COPI_0000003"),("copi:COPI_0000013","gas absorption","absorção de gás","copi:COPI_0000005"),("copi:COPI_0000014","vaporization","vaporização","copi:COPI_0000008"),("copi:COPI_0000089","heat exchange","troca de calor","copi:COPI_0000004")]:
    ids[iri]=iri
    cls(iri,en,pt,supers=[parent], nld=f"{en}: operation leaf kept from v1; its equivalence to 'process that realizes some <term function>' is emitted by the export", source="ODR-011 (leaf kept)")
w("copi:COPI_0000011 owl:disjointWith copi:COPI_0000012 .   # liquid × gas pressure increase: exclusive qualifier\n")
ids["copi:COPI_0000015"]="copi:COPI_0000015"
cls("copi:COPI_0000015","loss of containment","perda de contenção", supers=[PROCESS], nld="process in which contained material leaves its containment device other than through an outflow of its storing function", source="ODR-009 §3")

# ---------------------------------------------------------------- annotation properties used by the export
def annotation_property(key, en, nld):
    w(f'{nid(key)} a owl:AnnotationProperty ;')
    w(f'    rdfs:label "{en}"@en , "{esc(ANN[key]["label_pt"])}"@pt-br ;')
    a = ANN[key]
    for prop,val,lang in [("iof-av:naturalLanguageDefinition",nld,"en"),("iof-av:naturalLanguageDefinition",a["nld_pt"],"pt-br"),("skos:example",a["ex_en"],"en"),("skos:example",a["ex_pt"],"pt-br"),("iof-av:explanatoryNote",a["note_en"],"en"),("iof-av:explanatoryNote",a["note_pt"],"pt-br")]:
        w(f'    {prop} "{esc(val)}"@{lang} ;')
    if a.get("adapted"): w(f'    iof-av:adaptedFrom "{esc(a["adapted"])}" ;')
    for sr in ([] if key in ("fbTerm","definitionDefect") else ["ODR-025"]) + a["sources"]: w(f'    dcterms:source "{esc(sr)}" ;')
    w("    rdfs:isDefinedBy copi:copi-core .")
for key,en,nld in [("signature","signature","JSON signature of a term function: verb, secondary, tertiary, inflows, outflows, primary flow, interface, measured quantity, force, actuation, protection. A flow takes as value a class that carries a Functional Basis flow path or a declared COPI extension; the measured quantity is the quality class that the measurement content describes, and is filled only when an outflow is a measurement signal. Force says where the differentia of the term lies: 'functional', 'constructive' or 'mixed'; it is not filled on its own but derived from the kinds of differentia that step 3 of the method reads from the definition (functional, constructive, positional, parametric; more than one may hold): functional gives 'functional', constructive gives 'constructive', the two together give 'mixed', and a term whose differentia is only positional or parametric keeps the force of its genus. Actuation is the flow that commands the operation, given as a controlled flow value or 'none'; it applies only when the primary verb is Control magnitude and is 'not applicable' otherwise. Protection is 'yes' when the definition states a protective purpose and 'not declared' otherwise"),
                   ("primaryFunction","primary function","IRI of the function that gives the artifact its box (curation convention; design context)"),
                   ("identityFunction","identity function","IRI of the term function whose signature individuates the artifact type, alone or together with a declared differentia outside the signature"),
                   ("constructiveType","constructive type","constructive differentia of the term (gate, ball, shell-and-tube), kept as annotation, never as functional subclass"),
                   ("fbTerm","Functional Basis term","path, from the root of its table, of the term of the Functional Basis (Hirtz et al. 2002) that the class renders: 'Function/…' for the function terms of Table 5, 'Flow/…' for the flow terms of Table 3")]:
    annotation_property(key, en, nld)
w()
assert ids["fbTerm"] == FBTERM, ids["fbTerm"]

# ---------------------------------------------------------------- tertiary terms of the Functional Basis (2026-11-17)
# OWL only: the 24 tertiaries are subclasses of their secondaries; the parallel SKOS scheme fb: is gone. They are
# allocated here, after every earlier entity, so that no existing IRI moves.
from ann_functions import TERTIARIES
_PRIM_OF = {sk: fb for key,en,pt,fb,nld,secs in prim_defs for sk in secs}
for sk, tk, ten, tpt, tfb, tnld in TERTIARIES:
    sen, spt, sfb, snld = sec_nld[sk]
    cls(tk+"Function", ten, tpt, supers=[ids[sk+"Function"]], nld=tnld,
        adapted=f"Hirtz et al. (2002), Appendix B, tertiary '{tfb}' under '{sfb}'", fb=f"Function/{_PRIM_OF[sk]}/{sfb}/{tfb}")
# ---------------------------------------------------------------- definition defect (2026-12-01)
# The marks of ODR-027 §15 go on an annotation property of their own. Allocated here, after every earlier entity,
# so that no existing IRI moves.
DEFINITION_DEFECT = "copi:COPI_0001097"
annotation_property("definitionDefect", "definition defect", "mark that the definitions used for the class leave a gap the method records instead of filling: 'no_differentia' (the definition gives no differentia against the genus), 'differentia_by_reference' (the only differentia is the host the label already names) or 'unsupported_qualifier' (the label carries a qualifier no definition of the term states), followed, for the last two, by what the mark refers to")
w()
assert ids["definitionDefect"] == DEFINITION_DEFECT, ids["definitionDefect"]
# ---------------------------------------------------------------- material flows (2026-11-17)
# Material: no class is declared here. The Functional Basis material terms are rendered by the portions of matter of
# copi-vocab, which are participants of a material flow, not subclasses of flow. The path is asserted here; copi-vocab
# keeps the declarations. portion of fluid (COPI_0000037) and portion of fluid mixture (COPI_0000044) carry no path:
# they are declared COPI extensions. The measured quantities of sensors are qualities of copi-vocab too
# (COPI_0000052–55, 806, 807); they are listed in hirtz-coverage.csv, not here.
for iri,path in [(PORTION_GAS,"Flow/Material/Gas"),(PORTION_LIQ,"Flow/Material/Liquid"),(PORTION_SOLID,"Flow/Material/Solid"),(PORTION_MIXTURE,"Flow/Material/Mixture")]:
    w(f'{iri} {FBTERM} "{path}" .')
w()

assert CORR_USED == set(CORR), sorted(set(CORR) - CORR_USED)      # every row of Table 5 found its class
assert PT_INFINITIVE_USED == set(PT_INFINITIVE), sorted(set(PT_INFINITIVE) - PT_INFINITIVE_USED)
print("\n".join(OUT))
import sys
if MISSING:
    sys.stderr.write("MISSING ANNOTATIONS (%d): %s\n" % (len(MISSING), "; ".join(f"{k}:{f}" for k,f in MISSING)))
sys.stderr.write("ids: " + ", ".join(f"{k}={v}" for k,v in ids.items() if k not in v) + "\n")
