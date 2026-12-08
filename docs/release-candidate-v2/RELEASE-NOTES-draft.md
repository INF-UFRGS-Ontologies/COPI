# COPI — release notes (DRAFT, not published)

Draft for the release that follows `v2026-10-03`. Nothing here is published: the candidate is the
tip of branch `feat/copi-v2-release-candidate`, pinned by commit, with no tag and no merge into
`main`. Counts are against `v2026-10-03` and come from `scripts/release_diff.py`
(`diff-vs-v2026-10-03.csv`, one line per IRI) and `scripts/gen_obsolete_component.py`.

## What comes in

- **copi-core v2** (`components/v2/copi-core-v2.ttl`). Functions follow the Functional Basis
  (Hirtz et al. 2002): 8 primary, 20 secondary and 24 tertiary function classes, flows of
  material, energy and signal, and the relations `has inflow participant` / `has outflow
  participant`. copi-core v2 declares the IRIs of the paper core: 'operation' (COPI_0000001), with
  the labels and the definition it had, and the operation categories under it, the relation
  'functionally participates in' and the equipment categories. `copi-core.ttl` is unchanged and stays
  in the repository, but the release no longer imports it (`copi-edit.owl`, `copi-vocab.ttl`).
- **The corpus re-described on copi-core v2** (`components/copi-enriched.owl`). 964 live classes;
  553 IRIs are new. Every equipment class states its genus, the function it bears and, where the
  sources give them, its parts and the flows of its process.
- **Functional locations** as components of COPI: `copi-floc`, `copi-floc-lifecycle` and the
  generated `copi-floc-functions` (21 required-function specifications).
- **Two optional bridges**, kept as standalone modules outside the COPI release artefacts:
  `copi-floc-observation` (with its alignment with SOSA and IAO) and `copi-floc-maintenance`
  (with IOF Maintenance).
- **`copi-obsolete`** (`components/copi-obsolete.ttl`): the classes of `v2026-10-03` that are no
  longer described, kept on their IRIs as `owl:deprecated`.
- Portuguese labels of `v2026-10-03` are kept on every class whose English label did not change.
- Every class has at most one `rdfs:label` and one definition per language; further names are
  `skos:altLabel`.

## What goes out

No IRI of `v2026-10-03` is removed: all 767 are still subjects in the candidate. 166 of them are
deprecated: 67 functions, 76 processes and 23 part classes.

| Pointer | Classes | Meaning |
|---|---|---|
| `dcterms:isReplacedBy` | 11 | another class replaces it exactly |
| `oboInOwl:consider` | 90 | a class to look at that is not an exact substitute |
| none | 65 | no successor |

A deprecated process follows its function: when the function points to a class, the process
points to the process of that class.

## Incompatible changes

- **Classes no longer defined by equivalence.** 161 classes had an `owl:equivalentClass` axiom in
  `v2026-10-03`; 43 have one now. 147 classes of the release became primitive (`rdfs:subClassOf`
  the same expression): a reasoner no longer classifies an individual or a class under them from
  its function alone. An equivalence is kept only when the defining function is also borne
  outside the genus chain of the class. 12 classes went the other way.
- **Obsolete functions and processes.** Data typed with one of the 67 deprecated functions or 76
  deprecated processes stays valid but should move to the successor where there is one. Most
  specific term functions were replaced by a class of the Functional Basis (`consider`), which
  is more general than the function it replaces.
- **Parents changed.** 367 classes kept from the release have other named parents. Functions that
  were direct subclasses of `iof:DesignedFunction` are now under a Functional Basis class, and
  their processes under the corresponding process; equipment classes follow the genus read from
  the source definitions.
- **Classes that now fall under `iof:Assembly`.** `iof:Assembly`, asserted in the release on the
  equipment classes, is kept as an additional parent (ODR-013) where the reading of the genus had
  dropped it. Through the genus chains of the candidate, 26 more classes now fall under it: two of
  the release, COPI_0000152 'strainer' and COPI_0000336 'pump shaft', and 24 new IRIs:
  COPI_0000850 'centrifugal separator', COPI_0000863 'combustion engine', COPI_0000881 'controlled
  actuator', COPI_0000889 'crankshaft', COPI_0000890 'cyclone', COPI_0000893 'cylindrical vessel',
  COPI_0000920 'distillation separator', COPI_0000932 'dynamic mixer', COPI_0000997 'flash
  separator', COPI_0001207 'fluid filter', COPI_0001217 'fluid separator', COPI_0001234 'gas
  filter', COPI_0001264 'indicator housing', COPI_0001265 'indirect contact heat exchanger',
  COPI_0001268 'instrument housing', COPI_0001270 'internal combustion engine', COPI_0001324 'non
  tubular heat exchanger', COPI_0001349 'piston engine', COPI_0001383 'process column',
  COPI_0001398 'reboiler', COPI_0001402 'reciprocating piston engine', COPI_0001460 'temperature
  indicator housing', COPI_0001485 'tubular heat exchanger', COPI_0001502 'volute casing'. One more
  class of the release, COPI_0000744 'blanking cap pipe union', falls under it because the
  candidate reads its genus as `iof:Assembly`.
- **`signal transmission process`** (COPI_0000035) and its subclasses are `bfo:process`, no longer
  planned processes (ODR-024).
- **The equipment categories of the paper core are defined by copi-core v2.** COPI_0000016 to
  COPI_0000023 are defined by bearing a genus-level function of copi-core v2, no longer by a designed
  function realized in an operation category: 129 classes of the release no longer fall under one or more
  of COPI_0000016 to COPI_0000023 (by category: 0016 23, 0017 5, 0018 8, 0019 24, 0020 5, 0021 1, 0022 29,
  0023 44). Pump, compressor and centrifugal compressor bear a fluid machine function (verb Convert, by the
  author's decision of 2026-12-08), so they and the nine species of pump fall under COPI_0000016
  'momentum-transfer device'.
- **Two function classes moved to the current core.** COPI_0000068 'heat transfer function' and
  COPI_0000578 'mixing function' are deprecated with `dcterms:isReplacedBy` COPI_0001055 and
  COPI_0001028: the term passed to the current core (copi-core v2) with a new IRI and a new
  definition.
- **English labels changed** on 3 classes: COPI_0000025 'containment function' → 'material
  storing function'; COPI_0000044 'fluid mixture' → 'portion of fluid mixture'; COPI_0000393
  'fuel portion' → 'portion of fuel'.
- **Vessel.** drum (COPI_0000794), knock out drum (COPI_0000308) and accumulator (COPI_0000206) keep
  COPI_0000158 'vessel' as a parent (author's decision of 2026-12-08). The heat exchangers, cooler,
  condenser, cooling tower, absorber, kettle reboiler and sample cooler are no longer under vessel or
  pressure vessel (re-read from the sources: a heat exchanger is not a vessel). Storage tank, basin,
  hopper, silo, sump, sample bomb, pig receiver and demister are no longer under vessel (re-read from the
  sources: not a vessel).
- **Definitions.** `level` (copi-vocab) is defined as a quality of the contained fluid, not of the
  vessel. The definition of a class re-described in the corpus is the one of its row; classes
  kept unchanged by the function identity table keep the definition of the release.
- **Examples.** The functional-location codes and tags of the examples changed
  (`1000.U100.A.01.001`, three-digit tags).

## Known limits

- **Functional participation is not inferred at the level of classes.** The chain of COPI_0000002
  'functionally participates in' is `hasFunction ∘ realized in`; the export writes the function of an
  equipment class with `bearer of` (IOF has `hasFunction ⊑ bearer of`, not the converse), so no class
  of the corpus comes under a class defined by functional participation. An individual with an
  asserted `hasFunction` does. Guard 11 tests the chain on a probe class of the test module.
  (A participação funcional não é inferida no nível das classes, porque o export escreve a função com
  bearer of. Author's decision of 2026-12-08: the chain stays on `hasFunction`. No query or mapping of
  the tep3 dataset or of the comparison uses COPI_0000002 or COPI_0000805.)
- **The operations by primary verb (COPI_0001060 to COPI_0001067) are not under 'operation'
  (COPI_0000001)** (author's decision of 2026-12-08).

## Before a public release

- The author's review of the open items of the round (114 lines in COPIeditor's
  `author-review.csv`), the method experiment and the expert reviewers' judgment of a sample.
- 419 live classes of the corpus have no Portuguese label.
- 53 live classes of the corpus have no English definition: 51 part classes that have no row of
  their own in the corpus and 2 functions. The process of a Functional Basis function has a
  definition generated from the label of the function, marked as generated (28 classes).
- The ODK pipeline was not run on the candidate: `update_repo`, `make test` and the release
  targets. `OTHER_SRC` in the generated `Makefile` was edited by hand.
- The generated documentation was not regenerated.
- Version number, version IRI, tag and deposit.
- Consumers of the release that point to a deprecated class (the tep3 dataset crosswalk points
  to COPI_0000195) have to be migrated.
