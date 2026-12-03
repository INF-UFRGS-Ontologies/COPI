#!/bin/sh
# Regression tests of the copi-floc module (copi-floc, copi-floc-lifecycle and,
# when it has been generated, copi-floc-functions) and of its optional bridges
# (copi-floc-observation with its alignment, copi-floc-maintenance).
#
# Run from src/ontology:
#     make test-floc
# or, without the ODK container:
#     ROBOT="java -jar /path/to/robot.jar --catalog catalog-v001.xml" sh test/floc/run-tests.sh
#
# ROBOT must carry the --catalog option: the imports of BFO 2020, IOF Core and
# copi-floc are resolved through catalog-v001.xml, offline.
#
# Every check prints PASS, FAIL or SKIP; the script exits 1 if any check fails.

ROBOT=${ROBOT:-robot --catalog catalog-v001.xml}
T=test/floc
OUT=${FLOC_TEST_OUT:-tmp/floc-tests}
C=components
FUNCTIONS=$C/copi-floc-functions.ttl
GENERATORS="SubClass ClassAssertion PropertyAssertion"

mkdir -p "$OUT"
fail=0
pass() { echo "PASS  $1"; }
ko()   { echo "FAIL  $1"; fail=1; }
skip() { echo "SKIP  $1"; }

# merge NAME FILE... -> $OUT/NAME.owl (imports followed through the catalog)
merge() {
    name=$1; shift
    args=""
    for f in "$@"; do args="$args -i $f"; done
    $ROBOT merge $args -o "$OUT/$name.owl" > "$OUT/$name.merge.log" 2>&1
}

# reason NAME -> $OUT/NAME.reasoned.owl. ROBOT exits non-zero when the ontology
# is inconsistent or has an unsatisfiable class.
reason() {
    $ROBOT reason -i "$OUT/$1.owl" --reasoner HermiT \
        --axiom-generators "$GENERATORS" \
        -o "$OUT/$1.reasoned.owl" > "$OUT/$1.reason.log" 2>&1
}

# check_consistent NAME LABEL: HermiT, consistent and no unsatisfiable class
check_consistent() {
    if reason "$1"; then pass "$2: consistent, no unsatisfiable class (HermiT)"
    else ko "$2: HermiT failed, see $OUT/$1.reason.log"; fi
}

# check_inconsistent NAME LABEL: the ontology must be inconsistent
check_inconsistent() {
    if reason "$1"; then ko "$2: expected an inconsistency, HermiT found none"
    elif grep -qi "inconsistent" "$OUT/$1.reason.log"; then pass "$2: inconsistent, as expected (HermiT)"
    else ko "$2: HermiT failed for another reason, see $OUT/$1.reason.log"; fi
}

# check_profile NAME LABEL: OWL 2 DL profile
check_profile() {
    if $ROBOT validate-profile --profile DL -i "$OUT/$1.owl" -o "$OUT/$1.profile.txt" > "$OUT/$1.profile.log" 2>&1 \
        && grep -q "in profile" "$OUT/$1.profile.txt"
    then pass "$2: OWL 2 DL profile"
    else ko "$2: OWL 2 DL profile violations, see $OUT/$1.profile.txt"; fi
}

# check_no_rows NAME QUERY LABEL: violation query over the reasoned graph
check_no_rows() {
    q=$(basename "$2" .rq)
    if $ROBOT verify -i "$OUT/$1.reasoned.owl" --queries "$2" -O "$OUT" > "$OUT/$q.verify.log" 2>&1
    then pass "$3"
    else ko "$3: rows returned, see $OUT/$q.verify.log"; fi
}

# check_rows NAME QUERY LABEL: the rows must equal QUERY's .expected.csv
check_rows() {
    q=$(basename "$2" .rq)
    expected=$(dirname "$2")/$q.expected.csv
    if ! $ROBOT query -i "$OUT/$1.reasoned.owl" --query "$2" "$OUT/$q.csv" > "$OUT/$q.query.log" 2>&1; then
        ko "$3: query failed, see $OUT/$q.query.log"; return
    fi
    tr -d '\r' < "$OUT/$q.csv" > "$OUT/$q.actual.csv"
    if diff "$expected" "$OUT/$q.actual.csv" > "$OUT/$q.diff" 2>&1
    then pass "$3"
    else ko "$3: result differs from $expected, see $OUT/$q.diff"; fi
}

# copi-core v2 and copi-vocab without their owl:imports, as in
# components/v2/README-v2.md: the mirrors are merged explicitly instead.
grep -v 'owl:imports' $C/v2/copi-core-v2.ttl > "$OUT/core-v2-noimp.ttl"
grep -v 'owl:imports' $C/copi-vocab.ttl > "$OUT/vocab-noimp.ttl"
CORE="mirror/bfo.owl mirror/iof-core.owl $OUT/core-v2-noimp.ttl $OUT/vocab-noimp.ttl"

echo "== 1. Profile and consistency"
merge floc $C/copi-floc.ttl
check_profile floc "copi-floc"
check_consistent floc "copi-floc"
merge floc-lifecycle $C/copi-floc.ttl $C/copi-floc-lifecycle.ttl
check_profile floc-lifecycle "copi-floc + lifecycle"
check_consistent floc-lifecycle "copi-floc + lifecycle"
merge floc-core $CORE $C/copi-floc.ttl $C/copi-floc-lifecycle.ttl
check_profile floc-core "copi-floc + lifecycle + copi-core-v2"
check_consistent floc-core "copi-floc + lifecycle + copi-core-v2"
if [ -f $FUNCTIONS ]; then
    merge floc-all $CORE $C/copi-floc.ttl $C/copi-floc-lifecycle.ttl $FUNCTIONS
    check_profile floc-all "copi-floc + lifecycle + functions + copi-core-v2"
    check_consistent floc-all "copi-floc + lifecycle + functions + copi-core-v2"
else
    skip "copi-floc-functions has not been generated: checks with it are skipped"
fi

echo "== 2. Design phase: a position with no site"
merge t2 $C/copi-floc.ttl $C/copi-floc-lifecycle.ttl $T/t2-design-phase.ttl
check_consistent t2 "design-phase position"
check_rows t2 $T/t2-position-complete.rq "the position has code, tag, parent and planned period"
check_no_rows t2 $T/t2-no-site.rq "no individual is a bfo:site after reasoning"

if [ -f $FUNCTIONS ]; then
    echo "== 3. Required function"
    merge t3 $CORE $C/copi-floc.ttl $FUNCTIONS $T/t3-required-function.ttl
    check_consistent t3 "artifact that satisfies a storing position specification"
    check_no_rows t3 $T/t3-bearer-inferred.rq "the artifact is inferred to bear a storing function"
    merge t3-neg $CORE $C/copi-floc.ttl $FUNCTIONS $T/t3-required-function.ttl $T/t3-artifact-without-function.ttl
    check_inconsistent t3-neg "artifact declared without the function, satisfying the specification"

    echo "== 4. The trap: the site is not a bearer"
    merge t4 $CORE $C/copi-floc.ttl $FUNCTIONS $T/t3-required-function.ttl $T/t4-site-not-bearer.ttl
    check_consistent t4 "site linked to its specification and declared to bear no function"
    check_no_rows t4 $T/t4-site-not-bearer.rq "the site is not inferred to bear any function"
else
    echo "== 3. Required function"
    skip "copi-floc-functions has not been generated"
    echo "== 4. The trap: the site is not a bearer"
    skip "copi-floc-functions has not been generated"
fi

echo "== 5. Lifecycle"
merge t5 $C/copi-floc.ttl $C/copi-floc-lifecycle.ttl $T/t5-lifecycle.ttl
check_consistent t5 "four positions with status periods and a supersession"
check_rows t5 $T/t5-unoccupied.rq "unoccupied positions (core query, no lifecycle)"
check_rows t5 $T/t5-empty.rq "empty positions (in service, site with no open installation)"
check_rows t5 $T/t5-out-of-service.rq "positions out of service today, with optional successor"
check_rows t5 $T/t5-superseded.rq "superseded positions"
check_rows t5 $T/t5-recommissioned.rq "recommissioned positions"

echo "== 6. One site, two specifications over time"
merge t6 $C/copi-floc.ttl $C/copi-floc-lifecycle.ttl $T/t6-superseded-same-site.ttl
check_consistent t6 "same site specified by a superseded and a superseding specification"
check_rows t6 $T/t6-site-specifications.rq "the site has both specifications"
check_rows t6 $T/t6-in-service-at-site.rq "specification in service at the site today"

echo "== 7. Tag of an artifact at an instant"
merge t7 $C/copi-floc.ttl $C/copi-floc-lifecycle.ttl $T/t7-tag-at-instant.ttl
check_consistent t7 "artifact that changes position, site whose specification is superseded"
check_rows t7 $T/t7-tag-at-instant.rq "tag of each artifact at four instants"
check_no_rows t7 $T/t7-one-tag-per-instant.rq "no artifact has more than one tag at one instant"
check_rows t7 $T/t7-installed-at-some-time.rq "installed at some time at is derived from the installation periods"

echo "== 8. Generated IDs"
if [ -f $FUNCTIONS ]; then
    if python3 $T/check_generated_ids.py > "$OUT/generated-ids.log" 2>&1
    then pass "generated IDs (function + 10000) collide with no existing ID"
    else ko "generated IDs: see $OUT/generated-ids.log"; fi
else
    skip "copi-floc-functions has not been generated"
fi
# The committed component is what `make floc-functions` writes when run without
# arguments, byte for byte: the list of scripts/floc_function_specs.tsv and the
# component cannot drift apart.
if ${MAKE:-make} -s floc-functions-check > "$OUT/functions-check.log" 2>&1
then pass "make floc-functions without arguments reproduces the committed component byte for byte"
else ko "committed copi-floc-functions differs from what make floc-functions writes: see $OUT/functions-check.log"; fi
# The generator on function classes outside copi-core v2: one of copi-vocab
# (COPI_0000025) and one of copi-enriched (COPI_0000190, heating function), next to one of the core.
if python3 ../../scripts/gen_floc_function_specs.py --id-offset 10000 \
        --only COPI_0000025 COPI_0000190 COPI_0001033 --out "$OUT/functions-other-components.ttl" > "$OUT/generator.log" 2>&1 \
    && python3 $T/check_generated_ids.py "$OUT/functions-other-components.ttl" >> "$OUT/generator.log" 2>&1
then pass "generator on copi-vocab and copi-enriched functions: same ID rule, no collision"
else ko "generator on copi-vocab and copi-enriched functions: see $OUT/generator.log"; fi
merge gen-other $CORE $C/copi-enriched.owl $C/copi-floc.ttl "$OUT/functions-other-components.ttl"
check_profile gen-other "specifications generated for copi-vocab and copi-enriched functions"
check_consistent gen-other "specifications generated for copi-vocab and copi-enriched functions"
if python3 ../../scripts/gen_floc_function_specs.py --id-offset 10000 --only COPI_0000016 --out "$OUT/not-a-function.ttl" > "$OUT/generator-neg.log" 2>&1
then ko "generator accepted a class that is not a function (COPI_0000016)"
else pass "generator refuses a class that is not a function"; fi

if [ -f $FUNCTIONS ] && [ -f $T/cq/data.ttl ]; then
    echo "== 9. Competency queries"
    merge cq $CORE $C/copi-floc.ttl $C/copi-floc-lifecycle.ttl $FUNCTIONS $T/cq/data.ttl
    check_consistent cq "competency-query dataset"
    for q in $T/cq/cq*.rq; do
        check_rows cq "$q" "$(basename "$q" .rq)"
    done
else
    echo "== 9. Competency queries"
    skip "copi-floc-functions or the competency-query dataset is missing"
fi

# The optional bridges: copi-floc-observation (with its alignment with SOSA and
# IAO) and copi-floc-maintenance (with IOF Maintenance 202603, vendor/).
OBS=$C/copi-floc-observation.ttl
ALIGN=$C/copi-floc-observation-alignment.ttl
MAINT=$C/copi-floc-maintenance.ttl

echo "== 10. Observation bridge"
merge obs $OBS
check_profile obs "copi-floc-observation"
check_consistent obs "copi-floc-observation"
merge obs-align $ALIGN
check_profile obs-align "copi-floc-observation + alignment with SOSA and IAO"
check_consistent obs-align "copi-floc-observation + alignment with SOSA and IAO"
merge t10 $OBS $C/copi-floc-lifecycle.ttl $T/t10-observation.ttl
check_consistent t10 "pressure, level, composition, skin temperature and flow rate; site drained and filled again; instrument replaced"
check_rows t10 $T/t10-series-bearers.rq "label, series, characteristic and bearer: each magnitude has the bearer of its kind"
check_no_rows t10 $T/t10-no-bearer.rq "no characteristic without a bearer"
check_rows t10 $T/t10-instrument-at-instant.rq "the instrument that measured comes from the installation periods"
check_rows t10 $T/t10-one-series-across-swap.rq "instrument replaced, one series only"
check_rows t10 $T/t10-body-at-instant.rq "site drained and filled again: two fluid bodies, the same series"
check_rows t10 $T/t10-design-phase.rq "a series and its label exist for a position with no site"
check_no_rows t10 $T/t10-flow-no-body.rq "no observed flow rate of a process without a fluid body as participant"
merge t10-flow-control $OBS $T/t10-observation.ttl $T/t10-flow-no-body.ttl
check_consistent t10-flow-control "control: observed flow with no fluid body stated as participant (open world)"
cp $T/t10-flow-no-body.rq "$OUT/t10-flow-no-body-control.rq"
cp $T/t10-flow-no-body.expected.csv "$OUT/t10-flow-no-body-control.expected.csv"
check_rows t10-flow-control "$OUT/t10-flow-no-body-control.rq" "control: the participant check names the flow left without a fluid body"
merge t10-orphan $OBS $T/t10-observation.ttl $T/t10-bearerless.ttl
check_consistent t10-orphan "control: characteristics left without a bearer (open world)"
cp $T/t10-no-bearer.rq "$OUT/t10-bearerless.rq"
cp $T/t10-bearerless.expected.csv "$OUT/t10-bearerless.expected.csv"
check_rows t10-orphan "$OUT/t10-bearerless.rq" "control: the bearer check names the characteristics left without a bearer"
merge t10-neg-site $OBS $T/t10-observation.ttl $T/t10-neg-site-bearer.ttl
check_inconsistent t10-neg-site "pressure stated as a quality of the installation site"
merge t10-neg-level $OBS $T/t10-observation.ttl $T/t10-neg-level-of-vessel.ttl
check_inconsistent t10-neg-level "level stated as a quality of the vessel"
merge t10-sosa $ALIGN $T/t10-observation.ttl
check_consistent t10-sosa "observation examples with the alignment"
check_rows t10-sosa $T/t10-sosa-view.rq "SOSA reading at an instant: observed property, feature of interest, sensor"
check_no_rows t10-sosa $T/t10-sosa-site-not-feature.rq "no installation site is a feature of interest; the bearers are"
merge t10-neg-foi $ALIGN $T/t10-observation.ttl $T/t10-neg-site-feature.ttl
check_inconsistent t10-neg-foi "observation with the installation site as feature of interest"
check_no_rows t10-sosa $T/t10-foi-material.rq "every feature of interest is a material entity"
merge t10-foi-control $ALIGN $T/t10-observation.ttl $T/t10-foi-not-material.ttl
check_consistent t10-foi-control "control: observation with the flow process as feature of interest (not forbidden)"
cp $T/t10-foi-material.rq "$OUT/t10-foi-not-material.rq"
cp $T/t10-foi-not-material.expected.csv "$OUT/t10-foi-not-material.expected.csv"
check_rows t10-foi-control "$OUT/t10-foi-not-material.rq" "control: the material check names the process given as feature of interest"

echo "== 11. Maintenance bridge"
merge maint $MAINT
check_profile maint "copi-floc-maintenance + IOF Maintenance 202603"
check_consistent maint "copi-floc-maintenance + IOF Maintenance 202603"
merge t11 $MAINT $T/t11-maintenance.ttl
check_consistent t11 "work order and note on a position whose item is replaced"
check_rows t11 $T/t11-item-maintained.rq "the item that received the maintenance comes from the installation periods"
check_rows t11 $T/t11-record-position-items.rq "order and note stay on the position: item when created, item today"
check_no_rows t11 $T/t11-nothing-asserted-on-item.rq "no participant stated or derived; records concern the specification"
merge t11-neg $MAINT $T/t11-maintenance.ttl $T/t11-neg-order-on-site.ttl
check_inconsistent t11-neg "work order stated to concern the installation site"

echo "== 12. Bridges together, and their IDs"
if [ -f $FUNCTIONS ]; then
    merge bridges-all $CORE $C/copi-floc.ttl $C/copi-floc-lifecycle.ttl $FUNCTIONS $ALIGN $MAINT $T/t10-observation.ttl $T/t11-maintenance.ttl
else
    merge bridges-all $CORE $C/copi-floc.ttl $C/copi-floc-lifecycle.ttl $ALIGN $MAINT $T/t10-observation.ttl $T/t11-maintenance.ttl
fi
check_profile bridges-all "all modules, both bridges, the alignment, copi-core v2 and copi-vocab, with the examples"
check_consistent bridges-all "all modules, both bridges, the alignment, copi-core v2 and copi-vocab, with the examples"
if python3 $T/check_bridge_ids.py > "$OUT/bridge-ids.log" 2>&1
then pass "bridge IDs (COPI_0009101–COPI_0009199) are in the sub-range of their kind and used nowhere else"
else ko "bridge IDs: see $OUT/bridge-ids.log"; fi

if [ $fail -eq 0 ]; then echo "All copi-floc tests passed."; else echo "copi-floc tests FAILED."; fi
exit $fail
