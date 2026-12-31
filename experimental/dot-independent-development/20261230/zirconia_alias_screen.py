"""Read-only alias triage for ZIRCONIA-FLEXURE-SCREEN.md. Run with PYTHONPATH=.

Hits include mentions outside the material name, not counts of distinct zirconias.
In particular the Celik VITA YZ HT/ST/XT rows share 3Y/4Y/5Y designations but
those designations alone cannot identify the bodies made from Tosoh powders.
A missing article or powder alias does not prove novelty. Never auto-merge.
"""
import json
import re
import unicodedata
from urllib.parse import unquote

from materials_boundaries.database import Database


def screen(row):
    text = unicodedata.normalize("NFKC", unquote(json.dumps(row, ensure_ascii=False))).casefold()
    compact = re.sub(r"[^a-z0-9]", "", text)
    return {
        "article": "10.3390/ma18030684" in text or "ma18030684" in compact,
        "powder": "zpex" in compact,
        "family": any(term in compact for term in ("zirconia", "zirconiumdioxide",
                                                    "zirconiumoxide", "zro2", "ytzp", "ypsz"))
                  or "氧化锆" in text,
    }


def main():
    assert screen({"url": "https://doi.org/10.3390%2FMA18030684"})["article"]
    assert screen({"powder": "Zpex Smile"})["powder"]
    assert screen({"formula": "ZrO₂"})["family"]
    assert not any(screen({"name": "zirconium metal"}).values())
    db = Database()
    report = {"snapshot": db.snapshot, "admitted": False}
    family_keys = {}
    for name in ("sources", "identities", "grades", "states", "properties"):
        rows = getattr(db, name)
        matches = {key: [] for key in screen({})}
        for key, row in sorted(rows.items()):
            for flag, present in screen(row).items():
                if present:
                    matches[flag].append(key)
        family_keys[name] = matches["family"]
        report[name] = dict(total=len(rows), hits={k: len(v) for k, v in matches.items()},
                            sample={k: v[:8] for k, v in matches.items() if v})
    # Follow references as well as text: a state or property can mention
    # zirconia without the material itself being a zirconia body.
    owners = {}
    for table in ("identities", "states", "properties"):
        for key in family_keys[table]:
            row = getattr(db, table)[key]
            if table == "identities":
                owner = key
            else:
                state = row if table == "states" else db.states[row["material_state_id"]]
                owner = state["identity_id"]
            counts = owners.setdefault(owner, {
                "name": db.identities[owner]["name"],
                "identities": 0, "states": 0, "properties": 0,
            })
            counts[table] += 1
        assert sum(c[table] for c in owners.values()) == report[table]["hits"]["family"]
    report["family_mentions_by_owner"] = owners
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
