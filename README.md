# Lean Northwest Territories Law

This repository contains a bilingual Lean structure and cross-reference model of the Northwest Territories Acts and regulations listed in the Government of the Northwest Territories legislation catalogue. It uses official GNWT consolidation PDFs as input. It has no rules layer and is not an official publication or statement of law.

## Build status

The corpus generator, independent golden corpus, targeted model audit, independent position verifier, and core Lean build pass. All 33 instrument shards and 88 reference-proof shards pass `python3 tools/check_shards.py`; CI checks the groups in a dependency chain to keep each run bounded.

Lean is pinned to 4.23.0 and Lake to 5.0.0. The project uses Lean core only and contains no `sorry` or `native_decide`.

## Coverage

The generated inventory contains 806 instruments: 239 Acts and 567 regulations. Each instrument has a separate English and French layer.

| Generated measure | English | French |
| --- | ---: | ---: |
| Instruments | 806 | 806 |
| Sections | 27,352 | 27,627 |
| Subdivisions | 109,735 | 108,169 |
| Cross-references | 22,115 | 23,178 |
| Lean-proved dangling references | 3,073 | 3,411 |

Generated structural difference records: 131. Duplicate section designations within the same part or schedule context: 4,589. Named chapter mentions absent from the index: 7,394. These are reported as source-derived findings, not silently repaired. Full counts and fault records are in `results/counts.json` and `results/generated.json`.

## Method and verification

PDF pages are classified by layout before text is read. Side-by-side pages are split using word coordinates; whole-page English or French schedules and forms are classified separately. The independent golden corpus contains hand-read cases for bilingual structure, table references, part/schedule restarts, and language-specific page layouts. See `MODEL-AUDIT.md` for its targeted raw-PDF audit and `tools/check_golden.py` for reproducible golden checks.

`tools/verify_positions.py` independently rebuilds the English and French indexes and checks every stored reference position and dangling flag. `Gen/Proofs/` contains Lean theorems checking the generated dangling-reference list per instrument. `tools/check_shards.py` compiles the 33 instrument modules and 88 reference-proof shards one at a time. CI runs one reference-proof shard per matrix job with `max-parallel: 1`, then rejects prohibited proof escapes.

## Limits

- The catalogue contains 98 PDFs linked from a general documents area without `.a` or `.rN` type suffixes. They are retained in the inventory; source classification uses catalogue metadata rather than filename suffix alone.
- Page split audit classes include 687 pages with no extractable text, 861 pages with a word centered on the language gutter, 20 sparse pages with ambiguous language, and one wide page with ambiguous language. Ambiguous-language pages are recorded in the audit data and omitted from that page's language-specific parsed lines; the inventory itself is not dropped.
- The 687 no-text pages cannot contribute text-derived sections or references. Scanned or otherwise textless material may therefore be incomplete.
- The model audit is targeted, not a manual review of all 806 instruments. Related-provisions, amendments-not-in-force, and historical-note attribution rules were not testable because the corpus scan found no matching blocks.
- External statutes outside the catalogue remain external and are marked dangling when no position can be established in this corpus. The dangling list includes these, as well as unresolved in-corpus references.
- The generated files reflect the catalogue and consolidations fetched for this run. The GNWT updates consolidations, so regenerate before relying on a newer text.

The source licence and disclaimer are recorded verbatim in [LICENSE-NOTE.md](LICENSE-NOTE.md). Reproduction instructions are in [REPRODUCE.md](REPRODUCE.md); project scope is in [CHARTER.md](CHARTER.md).
