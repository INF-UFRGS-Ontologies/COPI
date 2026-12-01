#!/bin/sh
# Regression tests of the copi-floc module (copi-floc, copi-floc-lifecycle and,
# when it has been generated, copi-floc-functions).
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
# (COPI_0000025) and one of copi-enriched (COPI_0000197), next to one of the core.
if python3 ../../scripts/gen_floc_function_specs.py --id-offset 10000 \
        --only COPI_0000025 COPI_0000197 COPI_0001033 --out "$OUT/functions-other-components.ttl" > "$OUT/generator.log" 2>&1 \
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

if [ $fail -eq 0 ]; then echo "All copi-floc tests passed."; else echo "copi-floc tests FAILED."; fi
exit $fail
