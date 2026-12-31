"""Read-only source collision screen. Run with PYTHONPATH=. from repository root.

Search exact proposed IDs and DOI strings anywhere in native source metadata,
including resolver links. A hit requires manual review, not automatic merging.
An empty screen cannot exclude unindexed citations, alternate DOIs or synonyms.
It neither resolves the Colombian identity scope nor admits Ecuadorian states.
"""
import json
from pathlib import Path
from urllib.parse import unquote

from guadua_admission_gate import IDENTITY, SNAPSHOT, SOURCE
from materials_boundaries.database import Database


def hits(candidate, sources):
    doi = candidate["doi"].casefold()
    if not doi or not candidate["id"]:
        raise ValueError("missing source identifier")
    return sorted(key for key, row in sources.items()
                  if key == candidate["id"]
                  or doi in unquote(json.dumps(row, ensure_ascii=False)).casefold())


def main():
    db = Database()
    assert db.snapshot == SNAPSHOT
    assert "from Colombia" in db.identities[IDENTITY]["identity_scope"]
    path = Path(__file__).with_name("GUADUA_SOURCE_CROSSWALK.json")
    doc = json.loads(path.read_text(encoding="utf-8"))
    rows = doc["source_candidates"]
    assert len(rows) == len({r["id"] for r in rows}) == 2
    assert {r["doi"] for r in rows} == {SOURCE, "10.1016/j.dib.2023.109969"}
    for row in rows:
        encoded = row["doi"].upper().replace("/", "%2F")
        controls = {row["id"]: {}, "alias": {"urls": ["https://doi.org/" + encoded]},
                    "negative": {"doi": "10.0000/unrelated"}}
        assert hits(row, controls) == sorted([row["id"], "alias"])
        collisions = hits(row, db.sources)
        assert not collisions, (row["id"], collisions)
    print(json.dumps(dict(snapshot=db.snapshot, sources=len(db.sources),
                          candidates=len(rows), study=doc["study_key"],
                          source_hits=0, admitted=False)))


if __name__ == "__main__":
    main()
