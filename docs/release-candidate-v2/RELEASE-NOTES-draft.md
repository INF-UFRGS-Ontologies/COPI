# COPI — release notes (DRAFT, not published)

Draft for the release that follows `v2026-10-03`. Nothing here is published: the candidate is the
tip of branch `feat/copi-v2-release-candidate`, pinned by commit, with no tag and no merge into
`main`. Counts are against `v2026-10-03` and come from `scripts/release_diff.py`
(`diff-vs-v2026-10-03.csv`, one line per IRI) and `scripts/gen_obsolete_component.py`.

## What comes in

- **copi-core v2** (`components/v2/copi-core-v2.ttl`). Functions follow the Functional Basis
  (Hirtz et al. 2002): 8 primary, 20 secondary and 24 tertiary function classes, flows of
  material, energy and signal, and the relations `has inflow participant` / `has outflow
  participant`. `copi-core.ttl` is unchanged and still imported.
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
- **`signal transmission process`** (COPI_0000035) and its subclasses are `bfo:process`, no longer
  planned processes (ODR-024).
- **Two function classes moved to the current core.** COPI_0000068 'heat transfer function' and
  COPI_0000578 'mixing function' are deprecated with `dcterms:isReplacedBy` COPI_0001055 and
  COPI_0001028: the term passed to the current core (copi-core v2) with a new IRI and a new
  definition.
- **English labels changed** on 3 classes: COPI_0000025 'containment function' → 'material
  storing function'; COPI_0000044 'fluid mixture' → 'portion of fluid mixture'; COPI_0000393
  'fuel portion' → 'portion of fuel'.
- **Definitions.** `level` (copi-vocab) is defined as a quality of the contained fluid, not of the
  vessel. The definition of a class re-described in the corpus is the one of its row; classes
  kept unchanged by the function identity table keep the definition of the release.
- **Examples.** The functional-location codes and tags of the examples changed
  (`1000.U100.A.01.001`, three-digit tags).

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
