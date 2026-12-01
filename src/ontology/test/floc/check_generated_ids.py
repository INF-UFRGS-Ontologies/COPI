#!/usr/bin/env python3
"""
check_generated_ids.py — the IDs of copi-floc-functions collide with nothing.

Run from src/ontology (make test-floc does). Fails (exit 1) when
  1. a class of the generated component is not COPI_<n + OFFSET> for the
     function class COPI_<n> named by its 'required function kind' annotation;
  2. a generated ID falls outside the reserved range COPI_0010000–COPI_0019999;
  3. a generated ID is used as a subject in any other component, or is listed
     in copi-iri-map.tsv;
  4. any other file uses an ID of the reserved range at all.
Standard library only.
"""
import re
import sys
from pathlib import Path

OFFSET = 10000
LOW, HIGH = 10000, 19999
GENERATED = Path("components/copi-floc-functions.ttl")
OTHERS = [p for pat in ("components/*.ttl", "components/*.owl", "components/v2/*.ttl", "copi-edit.owl")
          for p in sorted(Path(".").glob(pat)) if p != GENERATED]
IRI_MAP = Path("copi-iri-map.tsv")
if len(sys.argv) > 1:  # for the self-test: an alternative generated file
    GENERATED = Path(sys.argv[1])

errors = []
text = GENERATED.read_text(encoding="utf-8")
pairs = re.findall(r"^copi:COPI_(\d{7}) a owl:Class ;.*?copi:COPI_0009050 copi:COPI_(\d{7}) ;", text, re.M | re.S)
if not pairs:
    errors.append(f"no generated class found in {GENERATED}")
generated = set()
for sid, fid in pairs:
    if int(sid) != int(fid) + OFFSET:
        errors.append(f"COPI_{sid} is not COPI_{fid} + {OFFSET}")
    if not LOW <= int(sid) <= HIGH:
        errors.append(f"COPI_{sid} is outside COPI_{LOW:07d}–COPI_{HIGH:07d}")
    generated.add(sid)

for path in OTHERS + ([IRI_MAP] if IRI_MAP.exists() else []):
    body = path.read_text(encoding="utf-8", errors="replace")
    if path.suffix == ".ttl":  # Turtle comment lines name the reserved range itself
        body = "\n".join(line for line in body.splitlines() if not line.lstrip().startswith("#"))
    used = set(re.findall(r"COPI_(\d{7})", body))
    for i in sorted(used & generated):
        errors.append(f"generated ID COPI_{i} is already used in {path}")
    for i in sorted(i for i in used - generated if LOW <= int(i) <= HIGH):
        errors.append(f"COPI_{i} in {path} is inside the range reserved for generated classes")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"{len(generated)} generated IDs, none used in {len(OTHERS)} other files or in {IRI_MAP}")
