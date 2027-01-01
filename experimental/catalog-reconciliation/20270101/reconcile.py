"""Reconcile the pinned public catalog in memory; optionally write a fresh native directory."""
import argparse
import hashlib
import json
from pathlib import Path

from materials_boundaries.database import Database, _read_native_tables

DIGEST = "2f959c2f9bebed15a9c900cb2da9683392574942402372f7a9f58243d2341a10"
RESULT = "eb882f4cdfc87355bc53119aa90b7069bfd0cf10394fb895f45dd09c9df6c76a"


def require(ok, label):
    if not ok:
        raise ValueError(label)


def reconcile():
    payload = Path(__file__).with_name("delta.json").read_bytes()
    require(hashlib.sha256(payload).hexdigest() == DIGEST, "delta checksum")
    delta = json.loads(payload)
    base = Database()
    require(base.snapshot == delta["base_snapshot"], "base changed; reconcile again")
    states, props = delta["states"], delta["properties"]
    source = delta["source"]
    old = base.sources[source["id"]]
    require(old["doi"] == source["doi"] == "10.3390/polym18091132", "article")
    require(old["license"] == source["license"], "license")
    require(len(states) == 8 and len(props) == 50, "batch size")
    require({s["identity_id"] for s in states} <= base.identities.keys(), "identity")
    require({p["id"] for p in props} == delta["table_cells"].keys(), "cell coverage")
    for p in props:
        require(p["id"] not in base.properties and p["source_id"] == source["id"], p["id"])
        token = delta["table_cells"][p["id"]]
        require("'" + token + "'" in p["basis_note"], "transcription")
        require(token.split(" ± ")[0] == p["reported_value"]["value_text"], "value")
        require(p["verification"]["independent_scientific_review"] is False, "review")
    for s in states:
        require(s["id"] not in base.states, "existing state")
        require(set(s["property_ids"]) == {p["id"] for p in props
                                         if p["material_state_id"] == s["id"]}, "state links")
    for key, count in (("retained_public_only_ids", 25), ("case_only_ids", 18)):
        rows = set(delta[key])
        require(len(rows) == count and rows <= base.properties.keys(), key)
    variants = delta["alternatives"]["properties"]
    require(len(variants) == 3 and variants.keys() <= base.properties.keys(), "variants")
    require(all("reported_value" not in v for v in variants.values()), "value conflict")

    # Build new lists; never mutate the baseline or apply disputed metadata.
    data = dict(base.data)
    for name, additions in (("materials", states), ("reference_properties", props)):
        data[name] = dict(data[name], records=data[name]["records"] + additions)
    data["sources"] = dict(data["sources"], records=[
        source if row["id"] == source["id"] else row for row in data["sources"]["records"]
    ])
    result = Database(data)
    require(result.snapshot == RESULT, "result fingerprint")
    require(all(result.properties[k] == v for k, v in base.properties.items()), "lost public row")
    require(len(result.properties) == 7374 and len(result.states) == 6004, "counts")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export", type=Path, help="new directory only; never use the package directory")
    args = parser.parse_args()
    db = reconcile()
    print(db.validate_scientific_contracts(), flush=True)
    if args.export:
        args.export.mkdir(exist_ok=False)
        for name, table in db.data.items():
            with (args.export / (name + ".json")).open("x", encoding="utf-8", newline="\n") as f:
                json.dump(table, f, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
                f.write("\n")
        restored = Database(_read_native_tables(args.export))
        require(restored.snapshot == RESULT, "native round trip")
        print("Verified native export:", restored.snapshot)
