import hashlib
import json
from importlib.resources import files

import pytest

from materials_boundaries.catalog import (
    _apply_reference_property_shards,
    read_catalog,
)
from materials_boundaries.database import Database, _read_native_tables
from materials_boundaries.validation import (
    _reject_constant,
    _strict_float,
    _strict_int,
    _unique_pairs,
)


def _canonical(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":")).encode("utf-8")


def test_shard_overlay_replaces_deletes_and_preserves_record_order(tmp_path):
    base = {"schema_version": 5, "records": [
        {"id": "refprop_a", "value": 1},
        {"id": "refprop_b", "value": 2},
    ]}
    base_bytes = json.dumps(base, separators=(",", ":")).encode("utf-8")
    shard_bytes = _canonical({"schema_version": 5, "records": [
        {"id": "refprop_a", "value": 3},
        {"id": "refprop_c", "value": 4},
    ]}) + b"\n"
    shard_name = "reference_properties.shard.polymer.0001.json"
    (tmp_path / shard_name).write_bytes(shard_bytes)
    manifest = {
        "format": "reference-properties-shards/1",
        "base_file": "reference_properties.json",
        "base_sha256": hashlib.sha256(base_bytes).hexdigest(),
        "base_record_count": 2,
        "result_record_count": 2,
        "upsert_record_count": 2,
        "deleted_record_count": 1,
        "addition_order": ["refprop_c"],
        "deleted_ids": ["refprop_b"],
        "shards": [{
            "file": shard_name,
            "category": "polymer",
            "record_count": 2,
            "sha256": hashlib.sha256(shard_bytes).hexdigest(),
        }],
    }
    (tmp_path / "reference_properties.shards.json").write_text(
        json.dumps(manifest), encoding="utf-8")

    merged = _apply_reference_property_shards(
        base, base_bytes, tmp_path, _unique_pairs, _reject_constant,
        _strict_float, _strict_int)

    assert merged["records"] == [
        {"id": "refprop_a", "value": 3},
        {"id": "refprop_c", "value": 4},
    ]


def test_shard_overlay_rejects_modified_shard(tmp_path):
    base = {"schema_version": 5, "records": [{"id": "refprop_a"}]}
    base_bytes = json.dumps(base, separators=(",", ":")).encode("utf-8")
    shard_name = "reference_properties.shard.polymer.0001.json"
    shard_bytes = _canonical({"schema_version": 5, "records": [{"id": "refprop_b"}]}) + b"\n"
    (tmp_path / shard_name).write_bytes(shard_bytes + b" ")
    manifest = {
        "format": "reference-properties-shards/1",
        "base_file": "reference_properties.json",
        "base_sha256": hashlib.sha256(base_bytes).hexdigest(),
        "base_record_count": 1,
        "result_record_count": 2,
        "upsert_record_count": 1,
        "deleted_record_count": 0,
        "addition_order": ["refprop_b"],
        "deleted_ids": [],
        "shards": [{
            "file": shard_name,
            "record_count": 1,
            "sha256": hashlib.sha256(shard_bytes).hexdigest(),
        }],
    }
    (tmp_path / "reference_properties.shards.json").write_text(
        json.dumps(manifest), encoding="utf-8")

    with pytest.raises(ValueError, match="shard digest mismatch"):
        _apply_reference_property_shards(
            base, base_bytes, tmp_path, _unique_pairs, _reject_constant,
            _strict_float, _strict_int)


def test_published_candidate_database_loads_all_shards_and_validates():
    data_dir = files("materials_boundaries").joinpath("data")
    manifest = json.loads(data_dir.joinpath("reference_properties.shards.json").read_bytes())
    base_bytes = data_dir.joinpath("reference_properties.json").read_bytes()
    assert hashlib.sha256(base_bytes).hexdigest() == manifest["base_sha256"]
    for shard in manifest["shards"]:
        raw = data_dir.joinpath(shard["file"]).read_bytes()
        assert len(raw) < 100 * 1024 * 1024
        assert hashlib.sha256(raw).hexdigest() == shard["sha256"]

    properties = read_catalog("reference_properties")
    database = Database(_read_native_tables(data_dir))
    assert len(properties["records"]) == manifest["result_record_count"]
    assert len(database.properties) == manifest["result_record_count"]
    assert len(database.identities) == 5_328
    assert len(database.states) == 5_986
    result = database.validate_scientific_contracts()
    assert result["status"] == "material_contracts_passed"
