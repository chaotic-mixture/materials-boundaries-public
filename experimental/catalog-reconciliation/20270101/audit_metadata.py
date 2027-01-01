"""Read-only field audit. Run beside reconcile.py with the repo root on PYTHONPATH.

Emit old and proposed values as JSON, not a replacement catalog. See METADATA-REVIEW.md.
The pinned reconstruction already checks equality of every original property.
"""
from copy import deepcopy
import hashlib
import json
from pathlib import Path

from reconcile import DIGEST, reconcile, require


# Both formulations cite the same paper. A source ID cannot identify a cell.
IVDRE_COLUMNS = {
    "refprop_ivdre2024_lpo3_rigid_pur_water_absorption_volume_percentage": "LPO-3",
    "refprop_ivdre2024_spo1_rigid_pur_water_absorption_volume_percentage": "SPO-1",
}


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
    if record["id"] in IVDRE_COLUMNS:
        column = IVDRE_COLUMNS[record["id"]]
        cells = [
            citation["locator"] for citation in candidate["evidence"]
            if "reported_value" in citation["supports"] or "uncertainty" in citation["supports"]
        ]
        expected = f"Table 10, water-absorption row, {column} column; displayed value and ± token"
        require(cells == [expected], f"Table 10: expected {column}")
        # Preparation is not a substitute for the immersion method.
        conditioning = candidate["conditions"]["conditioning"]["evidence"]
        require(any(c["locator"].startswith("§2.7,") and "condition" in c["supports"]
                    for c in conditioning), "missing cure evidence")
        for group in (candidate["evidence"], conditioning):
            methods = [c for c in group if "method" in c["supports"]]
            require(len(methods) == 1 and methods[0]["locator"].startswith("§2.8,")
                    and "condition" in methods[0]["supports"], "immersion method")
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


def check_column_swaps(properties, variants):
    """Exercise both wrong-column cases in memory, without editing the pinned delta."""
    left, right = IVDRE_COLUMNS
    for key, other in ((left, right), (right, left)):
        swapped = deepcopy(variants[key])
        swapped["evidence"] = deepcopy(variants[other]["evidence"])
        try:
            compare(properties[key], swapped)
        except ValueError as error:
            if str(error) != f"Table 10: expected {IVDRE_COLUMNS[key]}":
                raise
        else:
            raise AssertionError(f"Accepted mismatched Table 10 evidence for {key}")


if __name__ == "__main__":
    payload = Path(__file__).with_name("delta.json").read_bytes()
    require(hashlib.sha256(payload).hexdigest() == DIGEST, "delta checksum")
    variants = json.loads(payload)["alternatives"]["properties"]
    union = reconcile()
    report = {key: compare(union.properties[key], patch) for key, patch in variants.items()}
    require(sum(map(len, report.values())) == 7, "field count")
    check_column_swaps(union.properties, variants)
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
