"""Build a deterministic overlay when an updated property catalog is too large for Git."""
from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path


FORMAT = "reference-properties-shards/1"
DEFAULT_MAX_SHARD_BYTES = 45 * 1024 * 1024


def canonical(value) -> bytes:
    return json.dumps(value, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":")).encode("utf-8")


def load(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return value


def build(base_path: Path, updated_path: Path, materials_path: Path,
          output_dir: Path, max_shard_bytes: int = DEFAULT_MAX_SHARD_BYTES) -> dict:
    if max_shard_bytes <= 0 or max_shard_bytes >= 100 * 1024 * 1024:
        raise ValueError("max shard size must be positive and below GitHub's 100 MiB limit")
    base_bytes = base_path.read_bytes()
    base = load(base_path)
    updated = load(updated_path)
    materials = load(materials_path)
    if base.get("schema_version") != updated.get("schema_version"):
        raise ValueError("base and updated property schema versions differ")

    base_rows = base.get("records")
    updated_rows = updated.get("records")
    if not isinstance(base_rows, list) or not isinstance(updated_rows, list):
        raise ValueError("property catalogs must contain records arrays")
    base_by_id = {row["id"]: row for row in base_rows}
    updated_by_id = {row["id"]: row for row in updated_rows}
    if len(base_by_id) != len(base_rows) or len(updated_by_id) != len(updated_rows):
        raise ValueError("property catalog has missing or duplicate IDs")

    identities = {row["id"]: row["category"] for row in materials.get("identities", [])}
    states = {row["id"]: identities[row["identity_id"]]
              for row in materials.get("records", [])}
    upserts = {identifier: row for identifier, row in updated_by_id.items()
               if identifier not in base_by_id or row != base_by_id[identifier]}
    deleted_ids = sorted(base_by_id.keys() - updated_by_id.keys())
    addition_order = [row["id"] for row in updated_rows if row["id"] not in base_by_id]

    grouped = defaultdict(list)
    for identifier, row in upserts.items():
        state_id = row.get("material_state_id")
        if state_id not in states:
            raise ValueError(f"property references unknown material state: {identifier}")
        grouped[states[state_id]].append(row)

    output_dir.mkdir(parents=True, exist_ok=True)
    shard_entries = []
    prefix = canonical({"schema_version": base["schema_version"], "records": []})[:-2]
    suffix = b"]}"
    for category in sorted(grouped):
        rows = sorted(grouped[category], key=lambda row: row["id"])
        chunks = []
        current = []
        current_bytes = 0
        for row in rows:
            row_bytes = canonical(row)
            candidate_size = len(prefix) + current_bytes + len(row_bytes) + len(current) + len(suffix) + 1
            if candidate_size > max_shard_bytes and current:
                chunks.append(current)
                current = []
                current_bytes = 0
                candidate_size = len(prefix) + len(row_bytes) + len(suffix) + 1
            if candidate_size > max_shard_bytes:
                raise ValueError(f"single property record exceeds shard limit: {row['id']}")
            current.append((row, row_bytes))
            current_bytes += len(row_bytes)
        if current:
            chunks.append(current)

        for index, chunk in enumerate(chunks, start=1):
            filename = f"reference_properties.shard.{category}.{index:04d}.json"
            rows_in_chunk = [item[0] for item in chunk]
            raw = prefix + b",".join(item[1] for item in chunk) + suffix + b"\n"
            if len(raw) > max_shard_bytes:
                raise ValueError(f"shard exceeds configured limit: {filename}")
            (output_dir / filename).write_bytes(raw)
            shard_entries.append({"file": filename, "category": category,
                                  "record_count": len(rows_in_chunk),
                                  "sha256": hashlib.sha256(raw).hexdigest()})

    manifest = {
        "format": FORMAT,
        "base_file": "reference_properties.json",
        "base_sha256": hashlib.sha256(base_bytes).hexdigest(),
        "base_record_count": len(base_rows),
        "result_record_count": len(updated_rows),
        "upsert_record_count": len(upserts),
        "deleted_record_count": len(deleted_ids),
        "addition_order": addition_order,
        "deleted_ids": deleted_ids,
        "shards": shard_entries,
    }
    manifest_path = output_dir / "reference_properties.shards.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                             encoding="utf-8", newline="\n")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, required=True,
                        help="unmodified, publicly released reference_properties.json")
    parser.add_argument("--updated", type=Path, required=True,
                        help="complete updated reference_properties.json")
    parser.add_argument("--materials", type=Path, required=True,
                        help="updated materials.json used to assign shard categories")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--max-shard-bytes", type=int, default=DEFAULT_MAX_SHARD_BYTES)
    args = parser.parse_args()
    manifest = build(args.base, args.updated, args.materials,
                     args.output_dir, args.max_shard_bytes)
    print(json.dumps({key: manifest[key] for key in
                      ("base_record_count", "result_record_count", "upsert_record_count",
                       "deleted_record_count", "shards")}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
