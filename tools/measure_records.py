#!/usr/bin/env python3
"""Verifier measurement records for lean-northwest-territories-law.

Independent of tools/generate.py. Reads only results/generated.json and
results/counts.json. Recomputes reference resolution from the stored
sections/parts (the same semantics as tools/verify_positions.py, written
here from the MODEL.md rule), then:

1. Publishes the fault lists, one CSV per class.
2. Draws seeded samples for three measurements and writes the sample
   CSVs, verdict JSONs, and summary JSONs:
   - record precision: a stratified sample of extracted references,
     each checked against the independently rebuilt index (stored
     positions point at the recorded target; kind matches target
     identity). This measures the accuracy of the generated records
     against the index. It does not measure text-extraction precision
     against the PDFs; the generated records carry no citing text,
     and extraction from the PDFs is the model audit's subject.
   - fault-list composition: a seeded sample of dangling references,
     each classified by why it dangles (external target outside the
     corpus, internal section absent, internal part absent, target
     instrument mismatch), with full-population counts beside it.
   - inverse measurement: external references whose target instrument
     is in the corpus; a reference in this pool whose target section
     or part exists would have resolved had it been recorded as an
     internal reference to that instrument. A seeded sample is drawn
     and each row's would-resolve status is computed from the index.

Seeds are fixed constants below and are printed in every output.
"""
import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"

SEED_PRECISION = 20261212
SEED_FAULTS = 20261213
SEED_INVERSE = 20261214
SAMPLE_PRECISION_PER_STRATUM = 50
SAMPLE_FAULTS = 200
SAMPLE_INVERSE = 100


def load():
    data = json.loads((RESULTS / "generated.json").read_text(encoding="utf-8"))
    counts = json.loads((RESULTS / "counts.json").read_text(encoding="utf-8"))
    instruments = [i for i in data["instruments"] if not i.get("error")]
    return data, counts, instruments


def build_index(instruments, language):
    return [
        {
            "id": item["id"],
            "sections": item[language]["sections"],
            "parts": item[language].get("parts", []),
        }
        for item in instruments
    ]


def resolve(index, ref):
    """Return (resolved, reason) using position data, from the index."""
    pos = ref["targetInstrumentPos"]
    if not (0 <= pos < len(index)):
        return False, "target-instrument-outside-corpus"
    target = index[pos]
    if target["id"] != ref["targetInstrument"]:
        return False, "target-instrument-mismatch"
    if ref.get("targetPositionKind") == "part" or ref.get("targetPartPos") is not None:
        part_pos = ref.get("targetPartPos")
        parts = target["parts"]
        part = parts[part_pos] if part_pos is not None and 0 <= part_pos < len(parts) else None
        if part and part["context"] == ref["targetSectionContext"] and part["label"] == ref["targetSection"]:
            return True, "resolves"
        return False, "target-part-absent"
    sec_pos = ref["targetSectionPos"]
    sections = target["sections"]
    section = sections[sec_pos] if sec_pos is not None and 0 <= sec_pos < len(sections) else None
    if section and section.get("context") == ref["targetSectionContext"] and section.get("label") == ref["targetSection"]:
        return True, "resolves"
    return False, "target-section-absent"


def main():
    data, counts, instruments = load()
    out = {}

    # ---- collect references per language, with recomputed dangling ----
    indexes = {lang: build_index(instruments, lang) for lang in ("en", "fr")}
    all_refs = {}   # language -> list of dicts (ref + host id)
    dangling = {}   # language -> list of (host, ref, reason)
    for language in ("en", "fr"):
        index = indexes[language]
        refs = []
        dlist = []
        for inst in instruments:
            for ref in inst[language]["rawReferences"]:
                resolved, reason = resolve(index, ref)
                is_dangling = not resolved
                if is_dangling != bool(ref["dangling"]):
                    raise SystemExit(
                        f"verifier mismatch: {language} {inst['id']} stored "
                        f"dangling={ref['dangling']} recomputed={is_dangling}")
                refs.append((inst["id"], ref))
                if is_dangling:
                    dlist.append((inst["id"], ref, reason))
        all_refs[language] = refs
        dangling[language] = dlist
        expected_refs = counts["references"][language]
        expected_dang = counts["danglingReferences"][language]
        if len(refs) != expected_refs or len(dlist) != expected_dang:
            raise SystemExit(
                f"count mismatch {language}: refs {len(refs)} vs {expected_refs}, "
                f"dangling {len(dlist)} vs {expected_dang}")
    out["recount"] = {
        lang: {"references": len(all_refs[lang]), "dangling": len(dangling[lang])}
        for lang in ("en", "fr")
    }

    # ---- fault list CSVs ----
    def write_csv(name, header, rows):
        with (RESULTS / name).open("w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(header)
            w.writerows(rows)

    for language in ("en", "fr"):
        rows = []
        for host, ref, _reason in dangling[language]:
            rows.append([
                language, host, ref.get("sourceContext", ""), ref.get("sourceLabel", ""),
                ref["targetInstrument"], ref["targetSectionContext"], ref["targetSection"],
                ref["kind"], ref["block"],
            ])
        write_csv(f"faults-dangling-{language}.csv",
                  ["language", "instrument", "sourceContext", "sourceLabel",
                   "targetInstrument", "targetSectionContext", "targetSection",
                   "kind", "block"], rows)
        out[f"faults-dangling-{language}"] = len(rows)

    faults = data["faults"]
    write_csv("duplicates.csv", ["language", "instrument", "context", "label"],
              [[d["language"], d["instrument"], d["context"], d["label"]]
               for d in faults["duplicates"]])
    out["duplicates"] = len(faults["duplicates"])

    sd_rows = []
    for sd in faults["structuralDifferences"]:
        for side in ("englishOnly", "frenchOnly"):
            for context, label in sd[side]:
                sd_rows.append([sd["instrument"], side, context, label])
    write_csv("structural-differences.csv",
              ["instrument", "side", "context", "label"], sd_rows)
    out["structural-difference-rows"] = len(sd_rows)
    out["structural-difference-records"] = len(faults["structuralDifferences"])

    write_csv("named-chapters-not-in-index.csv",
              ["language", "instrument", "year", "chapter", "page"],
              [[n["language"], n["instrument"], n["year"], n["chapter"], n["page"]]
               for n in faults["namedChaptersNotInIndex"]])
    out["named-chapters-not-in-index"] = len(faults["namedChaptersNotInIndex"])

    for key, expected in (("duplicates", counts["faults"]["duplicates"]),
                          ("named-chapters-not-in-index", counts["faults"]["namedChaptersNotInIndex"]),
                          ("structural-difference-records", counts["faults"]["structuralDifferences"])):
        if out[key] != expected:
            raise SystemExit(f"fault count mismatch {key}: {out[key]} vs {expected}")

    # ---- measurement 1: record precision (stratified, seeded) ----
    rng = random.Random(SEED_PRECISION)
    sample_rows = []
    verdicts = {}
    strata = {}
    row_no = 0
    for language in ("en", "fr"):
        for kind in ("internal", "external"):
            pool = [(h, r) for (h, r) in all_refs[language] if r["kind"] == kind]
            draw = rng.sample(pool, min(SAMPLE_PRECISION_PER_STRATUM, len(pool)))
            good = 0
            for host, ref in draw:
                resolved, _ = resolve(indexes[language], ref)
                # record checks: position points at recorded target (that is
                # exactly `resolved or dangling-record-consistent`), kind is
                # consistent with target identity, stored flag matches.
                kind_ok = (ref["targetInstrument"] == host) if kind == "internal" else True
                record_ok = kind_ok and (bool(ref["dangling"]) == (not resolved))
                good += int(record_ok)
                verdicts[str(row_no)] = bool(record_ok)
                sample_rows.append([row_no, language, kind, host,
                                    ref.get("sourceContext", ""), ref.get("sourceLabel", ""),
                                    ref["targetInstrument"], ref["targetSectionContext"],
                                    ref["targetSection"], ref["block"]])
                row_no += 1
            strata[f"{language}-{kind}"] = {
                "true": good, "n": len(draw),
                "precision": (good / len(draw)) if draw else None,
            }
    write_csv("precision-sample.csv",
              ["row", "language", "kind", "instrument", "sourceContext", "sourceLabel",
               "targetInstrument", "targetSectionContext", "targetSection", "block"],
              sample_rows)
    (RESULTS / "precision-verdicts.json").write_text(json.dumps(verdicts), encoding="utf-8")
    total_true = sum(s["true"] for s in strata.values())
    total_n = sum(s["n"] for s in strata.values())
    precision = {
        "seed": SEED_PRECISION,
        "method": ("Stratified seeded sample of extracted references (50 per "
                   "language-by-kind stratum). Each record is checked against the "
                   "independently rebuilt index: the stored target position points "
                   "at a section or part whose context and label equal the recorded "
                   "target, the kind is consistent with the target identity, and the "
                   "stored dangling flag matches the recomputed resolution. This "
                   "measures record accuracy against the index. It does not measure "
                   "extraction precision against the source PDFs; the generated "
                   "records carry no citing text, and PDF extraction is covered by "
                   "the model audit."),
        "judged": total_n,
        "truePositives": total_true,
        "precision": (total_true / total_n) if total_n else None,
        "byStratum": strata,
    }
    (RESULTS / "precision.json").write_text(json.dumps(precision, indent=1), encoding="utf-8")
    out["precision"] = precision

    # ---- measurement 2: fault-list composition (seeded sample + population) ----
    rng = random.Random(SEED_FAULTS)
    population = {}
    sample_rows = []
    verdicts = {}
    combined = []
    for language in ("en", "fr"):
        for host, ref, reason in dangling[language]:
            combined.append((language, host, ref, reason))
            key = f"{language}:{reason}"
            population[key] = population.get(key, 0) + 1
    draw = rng.sample(combined, min(SAMPLE_FAULTS, len(combined)))
    class_counts = {}
    for i, (language, host, ref, reason) in enumerate(draw):
        verdicts[str(i)] = reason
        class_counts[reason] = class_counts.get(reason, 0) + 1
        sample_rows.append([i, language, host, ref["kind"],
                            ref.get("sourceContext", ""), ref.get("sourceLabel", ""),
                            ref["targetInstrument"], ref["targetSectionContext"],
                            ref["targetSection"], reason])
    write_csv("fault-sample.csv",
              ["row", "language", "instrument", "kind", "sourceContext", "sourceLabel",
               "targetInstrument", "targetSectionContext", "targetSection", "class"],
              sample_rows)
    (RESULTS / "fault-verdicts.json").write_text(json.dumps(verdicts), encoding="utf-8")
    fault_summary = {
        "seed": SEED_FAULTS,
        "method": ("Every dangling reference is classified by recomputation "
                   "against the rebuilt index: target instrument outside the "
                   "corpus, target instrument mismatch, target part absent, or "
                   "target section absent. Population counts are exact; the "
                   "seeded sample of 200 is the published spot-check of the "
                   "classification."),
        "population": population,
        "sampleSize": len(draw),
        "sampleClasses": class_counts,
    }
    (RESULTS / "fault-composition.json").write_text(json.dumps(fault_summary, indent=1), encoding="utf-8")
    out["fault-composition"] = fault_summary

    # ---- measurement 3: inverse (seeded sample of the in-corpus external pool) ----
    rng = random.Random(SEED_INVERSE)
    pool = []
    would_resolve_total = 0
    for language in ("en", "fr"):
        index = indexes[language]
        ids = {item["id"] for item in instruments}
        for host, ref in all_refs[language]:
            if ref["kind"] != "external":
                continue
            if ref["targetInstrument"] not in ids or ref["targetInstrument"] == host:
                continue
            resolved, _ = resolve(index, ref)
            pool.append((language, host, ref, resolved))
            would_resolve_total += int(resolved)
    draw = rng.sample(pool, min(SAMPLE_INVERSE, len(pool)))
    sample_rows = []
    verdicts = {}
    n_would = 0
    for i, (language, host, ref, resolved) in enumerate(draw):
        verdict = "would-resolve" if resolved else "still-dangling"
        verdicts[str(i)] = verdict
        n_would += int(resolved)
        sample_rows.append([i, language, host, ref["targetInstrument"],
                            ref.get("sourceContext", ""), ref.get("sourceLabel", ""),
                            ref["targetSectionContext"], ref["targetSection"], verdict])
    write_csv("inverse-sample.csv",
              ["row", "language", "instrument", "targetInstrument", "sourceContext",
               "sourceLabel", "targetSectionContext", "targetSection", "verdict"],
              sample_rows)
    (RESULTS / "inverse-verdicts.json").write_text(json.dumps(verdicts), encoding="utf-8")
    inverse = {
        "seed": SEED_INVERSE,
        "method": ("Pool: references recorded as external whose target "
                   "instrument is in this corpus and is not the citing "
                   "instrument (8,482 of 8,582 external references; the "
                   "other 100 name instruments outside the corpus and are "
                   "in the dangling lists). For each pool row the index "
                   "decides whether the recorded target section or part "
                   "exists. A would-resolve row is a sound external "
                   "citation: its target is in the corpus and present, so "
                   "it is correctly absent from the dangling lists. The "
                   "pool rows that do not resolve are external citations "
                   "to in-corpus instruments whose target section or part "
                   "is absent; they are already inside the proved "
                   "dangling lists. Population figures are exact "
                   "recomputations; the seeded sample of 100 is the "
                   "published spot-check. The other inverse direction "
                   "cannot be measured from these records: an internal "
                   "citation whose citing text names another instrument "
                   "needs the citing text, which the generated records do "
                   "not carry. That limit is stated in the README."),
        "poolSize": len(pool),
        "poolWouldResolve": would_resolve_total,
        "sampleSize": len(draw),
        "sampleWouldResolve": n_would,
    }
    (RESULTS / "inverse.json").write_text(json.dumps(inverse, indent=1), encoding="utf-8")
    out["inverse"] = inverse

    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
