# COPI ID ranges

One place for the reserved ranges of `COPI_NNNNNNN` identifiers. `copi-idranges.owl`, next to
this file, declares a single range (1–99999, one curator) for the ODK validator and does not
subdivide it; the subdivision is recorded here.

| Range | Owner | Where the IDs are declared | How they are allocated |
|---|---|---|---|
| 0000001–0000060 | copi-core (frozen) and copi-vocab | `components/copi-core.ttl`, `components/copi-vocab.ttl` | by hand |
| 0000061–0000999 | copi-enriched, with vocab classes reserved by hand inside it (383–403, 806–808) | `components/copi-enriched.owl`; registry `COPIeditor/enrichment/ontologies/copi-context/copi-iri-map.tsv` | sequentially by the editor: highest number in the map + 1 (`COPIeditor/scripts/regen_enriched_owl.py`, `allocate_missing_iris`) |
| 0001000–0001096 | copi-core v2 | `components/v2/copi-core-v2.ttl`, map in `components/v2/ids.txt` | by `components/v2/gen.py`, in order of first use |
| 0009001–0009099 | functional location module: copi-floc and copi-floc-lifecycle | `components/copi-floc.ttl`, `components/copi-floc-lifecycle.ttl` | by hand, next free number of the kind's sub-range (classes 9001–9019, object properties 9020–9039, data properties 9040–9049, annotation properties 9050–) |
| 0009101–0009199 | optional bridges of the functional location module: copi-floc-observation (9101–9149) and copi-floc-maintenance (9151–9199) | `components/copi-floc-observation.ttl`, `components/copi-floc-maintenance.ttl` | by hand, next free number of the kind's sub-range. Observation: classes 9101–9109, object properties 9120–9129, data properties 9140–9144. Maintenance: classes 9151–9159, object properties 9170–9179, data properties 9190–9194. `components/copi-floc-observation-alignment.ttl` declares no COPI term |
| 0010000–0019999 | generated classes of copi-floc-functions | `components/copi-floc-functions.ttl` | by `scripts/gen_floc_function_specs.py`: ID of the function class + 10000 (`make floc-functions`) |

Retired, never to be reused: **COPI_0009026** (has tag: its property chain had no time; replaced by
a query), **COPI_0009029** (requires function) and **COPI_0009030** (requires role).

In use inside 9001–9099 on 2026-12-01: 9001–9014, 9020–9025, 9027–9028, 9031–9037, 9040–9046,
9050. Free: 9015–9019, 9038–9039, 9047–9049, 9051–9099.

In use inside 9101–9199 on 2026-12-02: 9101–9104, 9120–9122, 9140–9141 (observation); 9151, 9170,
9190–9192 (maintenance). Free: 9105–9109, 9123–9129, 9142–9144, 9152–9159, 9171–9179, 9193–9194;
9110–9119, 9130–9139, 9145–9150 and 9160–9169, 9180–9189, 9195–9199 are unassigned to a kind.
`test/floc/check_bridge_ids.py` (part of `make test-floc`) fails when a bridge term leaves the
sub-range of its kind or an ID of the block appears in another component or in `copi-iri-map.tsv`
of this repository.

## The editor's allocator and these ranges

**Update of 2026-12-03** (COPIeditor branch `odr-024-026` at de0839d): the allocator now knows the
three ranges by name. `RESERVED_RANGES` in `scripts/regen_enriched_owl.py` lists 1000–1096,
9001–9199 and 10000–19999, and no number inside them is given to a class of the corpus, whatever
the base modules declare (test `tests/test_iri_allocation_skips_reserved.py`). The registry of the
round ODR-027 was adopted on that date: 508 rows, COPI_0000809–0000999 and COPI_0001200–0001516;
none falls in a reserved range. The annotation property 'definition defect' of copi-core v2 is
COPI_0001097, the first number after the block; the allocator steps over it because the module
declares it. The paragraphs below describe the state read on 2026-12-01 and are kept as a record.

State of `COPIeditor/scripts/regen_enriched_owl.py` read on 2026-12-01 (branch `odr-024-026` at d3c97b9; the file was last changed in c0f4bb9):

- It steps over 1000–1096: the block is listed in `PROTECTED_EXTRA` (lines 66–67), and the
  allocator skips every number in `used | PROTECTED_EXTRA | declared_copi_numbers()`
  (lines 249–253).
- It does **not** know 9001–9099, 9101–9199 or 10000–19999. `DECLARING_MODULES` (lines 40–44) lists
  copi-core, copi-vocab and copi-core v2 only, and no constant names either range. Nothing
  bounds the allocator from above.
- The highest number in the editor's map was 808 on that branch and date, so the next allocation is 809
  and the allocator reaches 9001 after about 8,090 allocations. `test/floc/check_generated_ids.py`
  fails if an ID of 10000–19999 appears in another component or in `copi-iri-map.tsv` of this
  repository; nothing yet checks 9001–9099 against the editor's map.
