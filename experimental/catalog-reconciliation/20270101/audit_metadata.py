"""Read-only field audit. Run beside reconcile.py with the repo root on PYTHONPATH.

Emit old and proposed values as JSON, not a replacement catalog. See METADATA-REVIEW.md.
The pinned reconstruction already checks equality of every original property.
"""
from copy import deepcopy
import hashlib
import json
from pathlib import Path

from reconcile import DIGEST, reconcile, require


def compare(record, variant):
    """Reject unexpected edits, including nested ones; never replace conditions wholesale."""
    azami = record["id"] == "refprop_azami2025_vpbs_hm_normalized"
    paths = {"evidence", "basis_note", "version"} if azami else {
        "evidence", "conditions.conditioning.evidence"
    }
    changes = {}
    candidate = deepcopy(record)

    def visit(target, patch, prefix=""):
        for key, value in patch.items():
            field = prefix + key
            require(key in target, field)
            if isinstance(value, dict):
                require(isinstance(target[key], dict) and value, field)
                visit(target[key], value, field + ".")
                continue
            require(field in paths and target[key] != value, field)
            if key == "evidence":
                require(isinstance(value, list) and value, field)
                for citation in value:
                    require(citation["source_id"] == record["source_id"], field)
                    require(citation["locator"].strip() and citation["supports"], field)
            changes[field] = {"before": target[key], "proposed": value}
            target[key] = deepcopy(value)

    visit(candidate, variant)
    require(changes.keys() == paths, record["id"])
    require(candidate["verification"]["independent_scientific_review"] is False, "review")
    for field, change in changes.items():
        parent = candidate
        keys = field.split(".")
        for key in keys[:-1]:
            parent = parent[key]
        require(parent[keys[-1]] == change["proposed"], field)
        parent[keys[-1]] = change["before"]
    require(candidate == record, "rollback")
    return changes


if __name__ == "__main__":
    payload = Path(__file__).with_name("delta.json").read_bytes()
    require(hashlib.sha256(payload).hexdigest() == DIGEST, "delta checksum")
    variants = json.loads(payload)["alternatives"]["properties"]
    union = reconcile()
    report = {key: compare(union.properties[key], patch) for key, patch in variants.items()}
    require(sum(map(len, report.values())) == 7, "field count")
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
