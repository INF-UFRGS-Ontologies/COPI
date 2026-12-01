# Competency queries of copi-floc

The seven competency queries of ODP-FL v0.8 (`ODP-FunctionalLocations/queries/cq1.rq` to `cq7.rq`),
restated for copi-floc 1.0.0-rc.1 and its three levels. `data.ttl` is the synthetic scenario of
v0.8; each `cqN.rq` has its expected rows in `cqN.expected.csv`, and `make test-floc` compares them.

| v0.8 | Here | What changed |
|---|---|---|
| CQ1 current item at the position of a code | `cq1.rq` | the code designates the specification; the item is reached through the site |
| CQ2 records anchored to the position of a tag | none | left for the observation bridge (datasets) and the maintenance bridge (notes) |
| CQ3 positions below a plant | `cq3.rq` | the hierarchy is on the specifications (COPI_0009021) |
| CQ4 positions that require a function | `cq4.rq` | read from the class of the specification (COPI_0009050); `fl:requiresFunction` is retired |
| CQ5 items within 10 m of a position | `cq5.rq` | coordinates stay on the installation site; installation read from the periods |
| CQ6 separation equipment, site and specification | `cq6.rq` | items selected by the function their position requires; equipment classes are in copi-core |
| CQ7 the concerns of one position | `cq7.rq` | the key is the specification; maintenance records left for the maintenance bridge |

The lifecycle queries (empty, decommissioned for good, recommissioned) are `../t5-*.rq`; the
design-phase check is `../t2-no-site.rq`.
