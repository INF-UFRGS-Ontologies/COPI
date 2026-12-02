#!/usr/bin/env python3
"""
check_bridge_ids.py — the IDs of the copi-floc bridges stay in their block.

Run from src/ontology (make test-floc does). The block COPI_0009101–COPI_0009199
belongs to the bridges: observation takes 9101–9149, maintenance 9151–9199,
each with sub-ranges per kind of term (see ID-RANGES.md). Fails (exit 1) when
  1. a term declared in a bridge has an ID outside the sub-range of its kind;
  2. a bridge declares a term with an ID outside its half of the block;
  3. an ID of the block is used in any other component, or is listed in
     copi-iri-map.tsv;
  4. an ID is declared twice.
The alignment file declares no COPI term. Standard library only.
"""
import re
import sys
from pathlib import Path

LOW, HIGH = 9101, 9199
BRIDGES = {
    Path("components/copi-floc-observation.ttl"): {
        "owl:Class": (9101, 9109), "owl:ObjectProperty": (9120, 9129), "owl:DatatypeProperty": (9140, 9144)},
    Path("components/copi-floc-maintenance.ttl"): {
        "owl:Class": (9151, 9159), "owl:ObjectProperty": (9170, 9179), "owl:DatatypeProperty": (9190, 9194)},
}
USERS = set(BRIDGES) | {Path("components/copi-floc-observation-alignment.ttl")}
OTHERS = [p for pat in ("components/*.ttl", "components/*.owl", "components/v2/*.ttl", "copi-edit.owl")
          for p in sorted(Path(".").glob(pat)) if p not in USERS]
IRI_MAP = Path("copi-iri-map.tsv")

errors, declared = [], {}
for path, ranges in BRIDGES.items():
    text = path.read_text(encoding="utf-8")
    for num, kind in re.findall(r"^copi:COPI_(\d{7}) a (owl:\w+)", text, re.M):
        n = int(num)
        if not LOW <= n <= HIGH:
            continue  # a term of another component, declared for reference
        if num in declared:
            errors.append(f"COPI_{num} is declared in {declared[num]} and in {path}")
        declared[num] = path
        if kind not in ranges:
            errors.append(f"COPI_{num} in {path}: no sub-range for {kind}")
        elif not ranges[kind][0] <= n <= ranges[kind][1]:
            lo, hi = ranges[kind]
            errors.append(f"COPI_{num} in {path} is a {kind} outside COPI_{lo:07d}–COPI_{hi:07d}")
if not declared:
    errors.append("no bridge term found")

alignment = Path("components/copi-floc-observation-alignment.ttl").read_text(encoding="utf-8")
for num in re.findall(r"^copi:COPI_(\d{7}) a owl:", alignment, re.M):
    errors.append(f"the alignment file declares COPI_{num}: it must declare no COPI term")

for path in OTHERS + ([IRI_MAP] if IRI_MAP.exists() else []):
    body = path.read_text(encoding="utf-8", errors="replace")
    if path.suffix == ".ttl":  # Turtle comment lines may name the block itself
        body = "\n".join(line for line in body.splitlines() if not line.lstrip().startswith("#"))
    for num in sorted({i for i in re.findall(r"COPI_(\d{7})", body) if LOW <= int(i) <= HIGH}):
        errors.append(f"COPI_{num} in {path} is inside the block reserved for the copi-floc bridges")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"{len(declared)} bridge IDs, each in the sub-range of its kind, none used in {len(OTHERS)} other files or in {IRI_MAP}")
