## Customize Makefile settings for copi
##
## If you need to customize your Makefile, make
## changes here rather than in the main Makefile

# Override base target: generated Makefile uses $(URIBASE)/COPI (uppercase, no path)
# which does not match actual COPI IRIs (https://www.inf.ufrgs.br/ontologies/copi/...).
$(ONT)-base.owl: $(EDIT_PREPROCESSED) $(OTHER_SRC) $(IMPORT_FILES)
	$(ROBOT_RELEASE_IMPORT_MODE) \
	reason --reasoner $(REASONER) --equivalent-classes-allowed asserted-only --exclude-tautologies structural --annotate-inferred-axioms false \
	relax $(RELAX_OPTIONS) \
	reduce -r $(REASONER) $(REDUCE_OPTIONS) \
	remove --base-iri $(ONTBASE) --axioms external --preserve-structure false --trim false \
	$(SHARED_ROBOT_COMMANDS) \
	annotate --link-annotation http://purl.org/dc/elements/1.1/type http://purl.obolibrary.org/obo/IAO_8000001 \
		--ontology-iri $(ONTBASE)/$@ $(ANNOTATE_ONTOLOGY_VERSION) \
		--output $@.tmp.owl && mv $@.tmp.owl $@

# Canonical ontology IRI = namespace URI (without filename suffix)
# = https://www.inf.ufrgs.br/ontologies/copi/
# index.php handles content negotiation at this URI.
$(ONT).owl: $(ONT)-full.owl
	$(ROBOT) annotate --input $< --ontology-iri $(ONTBASE)/ $(ANNOTATE_ONTOLOGY_VERSION) \
		convert -o $@.tmp.owl && mv $@.tmp.owl $@

$(ONT).ttl: $(ONT).owl
	$(ROBOT) annotate --input $< --ontology-iri $(ONTBASE)/ $(ANNOTATE_ONTOLOGY_VERSION) \
		convert --check false -f ttl -o $@.tmp.ttl && mv $@.tmp.ttl $@

# Scoped HermiT guard target (ODR-015)
# Merges copi-core + copi-core v2 + copi-vocab + copi-enriched + copi-obsolete + the functional
# location module (copi-floc, lifecycle, functions) + mirrors; reasons with HermiT;
# then verifies violation-style SPARQL guards.
# CHAIN_TEST_ABOX is test-only: not in OTHER_SRC, not imported by copi-edit.owl,
# does not appear in any release artefact.
GUARD_QUERIES = $(wildcard ../sparql/guards/guard-*.sparql)
REASONED_GRAPH = $(TMPDIR)/reasoned-copi.owl
CHAIN_TEST_ABOX = test/chain-participates-in-abox.ttl

$(REASONED_GRAPH): $(OTHER_SRC) $(CHAIN_TEST_ABOX) | $(TMPDIR)
	$(ROBOT) merge \
		-i mirror/bfo.owl \
		-i mirror/iof-core.owl \
		-i $(COMPONENTSDIR)/copi-core.ttl \
		-i $(COMPONENTSDIR)/copi-vocab.ttl \
		-i $(COMPONENTSDIR)/copi-enriched.owl \
		-i $(COMPONENTSDIR)/copi-floc.ttl \
		-i $(COMPONENTSDIR)/copi-floc-lifecycle.ttl \
		-i $(COMPONENTSDIR)/copi-floc-functions.ttl \
		-i $(COMPONENTSDIR)/v2/copi-core-v2.ttl \
		-i $(COMPONENTSDIR)/copi-obsolete.ttl \
		-i $(CHAIN_TEST_ABOX) \
		reason --reasoner HermiT \
			--equivalent-classes-allowed asserted-only \
			--exclude-tautologies structural \
		-o $@

.PHONY: guards
guards: $(REASONED_GRAPH)
	$(ROBOT) verify -i $< \
		--queries $(GUARD_QUERIES) \
		-O $(REPORTDIR)
	@echo "All COPI guards passed."

# ----------------------------------------
# Standalone module: copi-floc (ODR-015)
# ----------------------------------------
# copi-floc is BOTH a COPI component (merged into the copi-* release artefacts
# through copi-edit.owl) AND a module importable on its own: it imports only BFO
# and IOF-Core, so an ontology outside oil and gas can reuse the functional
# location pattern without pulling in COPI's equipment taxonomy. These targets
# publish that standalone form; they are built by all_odk and copied to the
# release directory with the other release assets.

FLOC_MODULES = copi-floc-lifecycle copi-floc-functions copi-floc-observation \
	copi-floc-observation-alignment copi-floc-maintenance
FLOC_MODULE_PRODUCTS = $(foreach m,$(FLOC_MODULES),$(m).owl $(m).ttl)
MODULE_PRODUCTS = copi-floc.owl copi-floc.ttl $(FLOC_MODULE_PRODUCTS)
RELEASE_ASSETS += $(MODULE_PRODUCTS)
all_odk: $(MODULE_PRODUCTS)

# Published WITHOUT merging the import closure (unlike copi-full): the point of
# the module is that it imports BFO 2020 and IOF-Core only, so importers resolve
# those themselves instead of receiving a second copy of them. The component's
# own owl:versionInfo is kept as the module's semantic version; the release adds
# only the dated versionIRI.
copi-floc.owl: $(COMPONENTSDIR)/copi-floc.ttl
	$(ROBOT) annotate --input $< \
		--ontology-iri $(ONTBASE)/$@ \
		--version-iri $(ONTBASE)/releases/$(VERSION)/$@ \
		convert -o $@.tmp.owl && mv $@.tmp.owl $@

copi-floc.ttl: $(COMPONENTSDIR)/copi-floc.ttl
	$(ROBOT) annotate --input $< \
		--ontology-iri $(ONTBASE)/$@ \
		--version-iri $(ONTBASE)/releases/$(VERSION)/$@ \
		convert --check false -f ttl -o $@.tmp.ttl && mv $@.tmp.ttl $@

# The other modules of the functional location pattern, published the same way, each as it
# is in components/ (imports kept, own owl:versionInfo kept): the position lifecycle and the
# generated specification classes, which are also components of the COPI release artefacts,
# and the two optional bridges, which are not (they import SOSA and IAO through the alignment,
# and IOF Maintenance). Nothing here publishes: the targets only build the files.

$(foreach m,$(FLOC_MODULES),$(m).owl): %.owl: $(COMPONENTSDIR)/%.ttl
	$(ROBOT) annotate --input $< \
		--ontology-iri $(ONTBASE)/$@ \
		--version-iri $(ONTBASE)/releases/$(VERSION)/$@ \
		convert -o $@.tmp.owl && mv $@.tmp.owl $@

$(foreach m,$(FLOC_MODULES),$(m).ttl): %.ttl: $(COMPONENTSDIR)/%.ttl
	$(ROBOT) annotate --input $< \
		--ontology-iri $(ONTBASE)/$@ \
		--version-iri $(ONTBASE)/releases/$(VERSION)/$@ \
		convert --check false -f ttl -o $@.tmp.ttl && mv $@.tmp.ttl $@

.PHONY: modules
modules: $(MODULE_PRODUCTS)

# ----------------------------------------
# Generated component: copi-floc-functions
# ----------------------------------------
# One '<F> position specification' class per function class of copi-core v2,
# written by scripts/gen_floc_function_specs.py; never edited by hand. The ID
# of a generated class is the ID of its function class plus the offset
# (COPI_0010000–COPI_0019999). The function classes generated are the ones
# listed, each with its reason, in scripts/floc_function_specs.tsv: the target
# run without arguments reproduces the committed component byte for byte, and
# floc-functions-check (part of test-floc) fails when it does not. To generate
# for other classes without touching the list, pass them on the command line
# (make floc-functions FLOC_FUNCTIONS="COPI_0001021 ..."); an empty list file
# variable (make floc-functions FLOC_FUNCTION_LIST=) generates all of copi-core v2.
FLOC_FUNCTION_ID_OFFSET = 10000
FLOC_FUNCTION_LIST = ../../scripts/floc_function_specs.tsv
FLOC_FUNCTIONS =
FLOC_FUNCTIONS_CMD = python3 ../../scripts/gen_floc_function_specs.py --id-offset $(FLOC_FUNCTION_ID_OFFSET) \
	$(if $(strip $(FLOC_FUNCTIONS)),--only $(FLOC_FUNCTIONS),$(if $(strip $(FLOC_FUNCTION_LIST)),--list $(FLOC_FUNCTION_LIST)))

.PHONY: floc-functions floc-functions-check
floc-functions:
	$(FLOC_FUNCTIONS_CMD)

floc-functions-check:
	$(FLOC_FUNCTIONS_CMD) --check

# ----------------------------------------
# copi-floc module tests (regression)
# ----------------------------------------
# Profile and HermiT on copi-floc, copi-floc + lifecycle and both with
# copi-core v2; the design-phase, required-function, site-is-not-a-bearer and
# lifecycle scenarios; the competency queries; the optional bridges
# (copi-floc-observation with its alignment with SOSA and IAO,
# copi-floc-maintenance with IOF Maintenance 202603). Test ABoxes live in test/floc/,
# are imported by no component and appear in no release artefact. The checks
# that need the generated component copi-floc-functions are skipped, and said
# to be, while it has not been generated.
.PHONY: test-floc
test-floc: | $(TMPDIR)
	ROBOT="$(ROBOT)" FLOC_TEST_OUT=$(TMPDIR)/floc-tests sh test/floc/run-tests.sh
