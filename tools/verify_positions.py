#!/usr/bin/env python3
"""Independently recompute corpus reference positions and dangling status."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT / "results/generated.json").read_text(encoding="utf-8"))
counts = json.loads((ROOT / "results/counts.json").read_text(encoding="utf-8"))
instruments = [item for item in data["instruments"] if not item.get("error")]
totals = {"en": {"references": 0, "dangling": 0}, "fr": {"references": 0, "dangling": 0}}
errors = []

for language in ("en", "fr"):
    index = [
        {
            "id": item["id"],
            "sections": item[language]["sections"],
            "parts": item[language].get("parts", []),
        }
        for item in instruments
    ]
    for instrument in instruments:
        for ref in instrument[language]["rawReferences"]:
            totals[language]["references"] += 1
            target_pos = ref["targetInstrumentPos"]
            target = index[target_pos] if 0 <= target_pos < len(index) else None
            resolved = target is not None and target["id"] == ref["targetInstrument"]
            if resolved and ref.get("targetPositionKind") == "part":
                part_pos = ref.get("targetPartPos")
                part = target["parts"][part_pos] if part_pos is not None and 0 <= part_pos < len(target["parts"]) else None
                resolved = bool(part and part["context"] == ref["targetSectionContext"]
                                and part["label"] == ref["targetSection"])
            elif resolved:
                section_pos = ref["targetSectionPos"]
                section = target["sections"][section_pos] if 0 <= section_pos < len(target["sections"]) else None
                resolved = bool(section and section.get("context") == ref["targetSectionContext"]
                                and section.get("label") == ref["targetSection"])
            dangling = not resolved
            totals[language]["dangling"] += int(dangling)
            if dangling != ref["dangling"]:
                errors.append((language, instrument["id"], ref, f"stored dangling={ref['dangling']}, recomputed={dangling}"))
            if ref["kind"] == "internal" and ref["targetInstrument"] != instrument["id"]:
                errors.append((language, instrument["id"], ref, "internal target points to another instrument"))

for language in ("en", "fr"):
    for key, output_key in (("references", "references"), ("dangling", "danglingReferences")):
        if totals[language][key] != counts[output_key][language]:
            errors.append((language, None, None,
                           f"{key} count differs: generated={counts[output_key][language]}, recomputed={totals[language][key]}"))

if errors:
    for language, instrument, ref, problem in errors[:25]:
        print(f"FAIL {language} {instrument}: {problem}; reference={ref}")
    raise SystemExit(f"Independent verifier failed with {len(errors)} discrepancy(s)")

print(json.dumps({"verdict": "PASS", "instruments": len(instruments), "positionsChecked": totals}, indent=2))
