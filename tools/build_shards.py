#!/usr/bin/env python3
"""Emit Lean directory/reference shards from the source-derived corpus."""
from __future__ import annotations
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "results" / "generated.json"
GEN = ROOT / "Gen"
GROUP = 25
DIRECTORY_GROUP = 5
PROOF_REFERENCE_LIMIT = 600
# A single `decide` over more references than this in one theorem killed
# the hosted CI runner for the Business Corporations Act (473 English and
# 456 French references; the largest runner-verified single theorem is
# 438). Above this threshold the generator emits chunk theorems over
# slices of the reference array, joined by the kernel lemma
# `danglingReferencesAt_append` in NorthwestTerritoriesLaw/Basic.lean.
# The published check keeps its whole-instrument form and name.
PROOF_CHUNK_THRESHOLD = 440
PROOF_CHUNK_SIZE = 60


def q(s: str) -> str:
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\r', '\\r') + '"'


def arr(xs):
    return "#[" + ", ".join(xs) + "]"


def lean_section(sec):
    subs = [f"{{ kind := {q(x['kind'])}, label := {q(x['label'])} }}" for x in sec['subdivisions']]
    return "{ identity := { context := %s, label := %s }, subdivisions := %s }" % (
        q(sec['context']), q(sec['label']), arr(subs))


def lean_ref(r):
    kind = "internal" if r['kind'] == "internal" else "external"
    blocks = {"operative": "operative", "relatedProvisions": "relatedProvisions",
              "amendmentsNotInForce": "amendmentsNotInForce", "historicalNote": "historicalNote", "table": "table"}
    source_pos = "none" if r.get('sourceSectionPos') is None else f"some {r['sourceSectionPos']}"
    target_part_pos = "none" if r.get('targetPartPos') is None else f"some {r['targetPartPos']}"
    return ("{ sourceSectionPos := %s, sourceContext := %s, sourceLabel := %s, targetInstrument := %s, targetInstrumentPos := %d, targetPartPos := %s, "
            "targetSectionContext := %s, targetSection := %s, targetSectionPos := %d, "
            "kind := .%s, block := .%s }" % (
        source_pos, q(r['sourceContext']), q(r['sourceLabel']), q(r['targetInstrument']), r['targetInstrumentPos'], target_part_pos,
        q(r['targetSectionContext']), q(r['targetSection']), r['targetSectionPos'],
        kind, blocks[r['block']]))


def main():
    data = json.loads(DATA.read_text())
    records = [x for x in data['instruments'] if not x.get('error')]
    if GEN.exists():
        shutil.rmtree(GEN)
    (GEN / "Proofs").mkdir(parents=True)
    instrument_modules = []
    for start in range(0, len(records), GROUP):
        group_no = start // GROUP
        file = GEN / f"Instruments{group_no:03d}.lean"
        out = ["import NorthwestTerritoriesLaw.Basic", "set_option maxRecDepth 8192", "set_option maxHeartbeats 0", "namespace NorthwestTerritoriesLaw.Gen"]
        for i, inst in enumerate(records[start:start+GROUP], start):
            name = f"i{i:04d}"
            for lang in ("en", "fr"):
                parsed = inst[lang]
                refs = parsed["rawReferences"]
                dangling = [r for r in refs if r["dangling"]]
                out.append(f"def {lang}Refs_{name} : Array Reference := {arr([lean_ref(r) for r in refs])}")
                out.append(f"def {lang}ExpectedDangling_{name} : Array Reference := {arr([lean_ref(r) for r in dangling])}")
        out.append("end NorthwestTerritoriesLaw.Gen")
        file.write_text("\n".join(out) + "\n")
        instrument_modules.append(f"Gen.Instruments{group_no:03d}")

    # Position-stable directory fragments. Every fragment follows the official
    # catalogue order and concatenates into the positions stored in references.
    for lang in ("en", "fr"):
        for start in range(0, len(records), DIRECTORY_GROUP):
            group_no = start // DIRECTORY_GROUP
            out = ["import NorthwestTerritoriesLaw.Basic",
                   "set_option maxRecDepth 16384", "set_option maxHeartbeats 0",
                   "namespace NorthwestTerritoriesLaw.Gen"]
            rows = records[start:start+DIRECTORY_GROUP]
            entries = []
            for i, inst in enumerate(rows, start):
                sections = arr([lean_section(s) for s in inst[lang]['sections']])
                parts = arr(["{ context := %s, label := %s }" % (q(p['context']), q(p['label'])) for p in inst[lang].get('parts', [])])
                entry_name = f"{lang}Entry{i:04d}"
                entry_value = f"{{ id := {q(inst['id'])}, parts := {parts}, sections := {sections} }}"
                out.append(f"def {entry_name} : InstrumentIndexEntry := {entry_value}")
                entries.append(entry_name)
            out.append(f"def {lang}Directory{group_no:03d} : Array InstrumentIndexEntry := #[{', '.join(entries)}]")
            out.append("end NorthwestTerritoriesLaw.Gen")
            (GEN / f"{lang.title()}Directory{group_no:03d}.lean").write_text("\n".join(out)+"\n")
        chunks = len(range(0, len(records), DIRECTORY_GROUP))
        modules = [f"Gen.{lang.title()}Directory{n:03d}" for n in range(chunks)]
        out = ["import NorthwestTerritoriesLaw.Basic", *[f"import {m}" for m in modules],
               "set_option maxRecDepth 8192", "set_option maxHeartbeats 0",
               "namespace NorthwestTerritoriesLaw.Gen"]
        out.append(f"def {lang}Directory : Array InstrumentIndexEntry := " + " ++ ".join(
            f"{lang}Directory{n:03d}" for n in range(chunks)))
        out.append(f"def {lang}DirectoryChunks : Array (Array InstrumentIndexEntry) := #[" + ", ".join(
            f"{lang}Directory{n:03d}" for n in range(chunks)) + "]")
        out.append(f"def {lang}EntryAt (pos : Nat) : Option InstrumentIndexEntry :=\n"
                   f"  ({lang}DirectoryChunks[pos / {DIRECTORY_GROUP}]?).bind (fun chunk => chunk[pos % {DIRECTORY_GROUP}]?)")
        out.append("end NorthwestTerritoriesLaw.Gen")
        (GEN / f"Index{lang.title()}.lean").write_text("\n".join(out)+"\n")

    proof_units = []
    for i, inst in enumerate(records):
        language_weights = {lang: len(inst[lang]["rawReferences"]) for lang in ("en", "fr")}
        total_weight = sum(language_weights.values())
        if total_weight > PROOF_REFERENCE_LIMIT:
            # Keep especially large bilingual acts from turning one kernel
            # check into a long-running runner task. Each language remains a
            # complete equality check for this instrument.
            proof_units.extend(([(i, inst, lang)], language_weights[lang]) for lang in ("en", "fr"))
        else:
            proof_units.append(([(i, inst, None)], total_weight))

    proof_groups = []
    pending = []
    pending_weight = 0
    for unit, weight in proof_units:
        if pending and pending_weight + weight > PROOF_REFERENCE_LIMIT:
            proof_groups.append(pending)
            pending = []
            pending_weight = 0
        pending.extend(unit)
        pending_weight += weight
        if pending_weight >= PROOF_REFERENCE_LIMIT:
            proof_groups.append(pending)
            pending = []
            pending_weight = 0
    if pending:
        proof_groups.append(pending)

    for proof_no, group in enumerate(proof_groups):
        starts = [i for i, _, _ in group]
        instrument_groups = sorted({i // GROUP for i in starts})
        out = ["import Gen.IndexEn", "import Gen.IndexFr",
               *[f"import Gen.Instruments{group_no:03d}" for group_no in instrument_groups],
               "set_option maxRecDepth 8192", "set_option maxHeartbeats 0",
               "namespace NorthwestTerritoriesLaw.Gen"]
        for i, inst, language in group:
            name = f"i{i:04d}"
            for lang in (language,) if language is not None else ("en", "fr"):
                refs = inst[lang]["rawReferences"]
                if len(refs) > PROOF_CHUNK_THRESHOLD:
                    bounds = [(s, min(s + PROOF_CHUNK_SIZE, len(refs)))
                              for s in range(0, len(refs), PROOF_CHUNK_SIZE)]
                    for ci, (a, b) in enumerate(bounds):
                        chunk_dangling = [r for r in refs[a:b] if r["dangling"]]
                        out.append(
                            f"theorem check_{lang}_{name}_part{ci} : danglingReferencesAt {lang}EntryAt "
                            f"({lang}Refs_{name}.extract {a} {b}) = "
                            f"{arr([lean_ref(r) for r in chunk_dangling])} := by decide")
                    split_expr = f"{lang}Refs_{name}.extract {bounds[0][0]} {bounds[0][1]}"
                    for a, b in bounds[1:]:
                        split_expr = f"({split_expr}) ++ ({lang}Refs_{name}.extract {a} {b})"
                    parts = ", ".join(f"check_{lang}_{name}_part{ci}" for ci in range(len(bounds)))
                    out.append(
                        f"theorem check_{lang}_{name} : danglingReferencesAt {lang}EntryAt "
                        f"{lang}Refs_{name} = {lang}ExpectedDangling_{name} := by")
                    out.append(f"  have hsplit : {lang}Refs_{name} = {split_expr} := by decide")
                    out.append("  rw [hsplit]")
                    out.append(f"  simp only [danglingReferencesAt_append, {parts}]")
                    out.append("  decide")
                else:
                    out.append(f"theorem check_{lang}_{name} : danglingReferencesAt {lang}EntryAt {lang}Refs_{name} = {lang}ExpectedDangling_{name} := by decide")
        out.append("end NorthwestTerritoriesLaw.Gen")
        (GEN / "Proofs" / f"Shard{proof_no:03d}.lean").write_text("\n".join(out)+"\n")

    root = ["import Gen.IndexEn", "import Gen.IndexFr", "namespace NorthwestTerritoriesLaw.Gen",
            "end NorthwestTerritoriesLaw.Gen"]
    (GEN / "Basic.lean").write_text("\n".join(root)+"\n")
    meta = {"instruments": len(records), "instrumentShards": len(instrument_modules),
            "directoryShardsPerLanguage": len(range(0, len(records), DIRECTORY_GROUP)),
            "proofShards": len(proof_groups), "proofReferenceLimit": PROOF_REFERENCE_LIMIT,
            "instrumentsPerInstrumentShard": GROUP,
            "directoryInstrumentsPerShard": DIRECTORY_GROUP}
    (ROOT / "results" / "shards.json").write_text(json.dumps(meta, indent=2)+"\n")
    print(json.dumps(meta))

if __name__ == "__main__":
    main()
