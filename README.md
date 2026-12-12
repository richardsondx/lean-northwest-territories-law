<p align="center">
  <img src="assets/banner.svg" alt="Lean Northwest Territories Law, Les lois des Territoires du Nord-Ouest en Lean" width="880">
</p>

# Lean Northwest Territories Law

[![lean](https://github.com/richardsondx/lean-northwest-territories-law/actions/workflows/lean.yml/badge.svg)](https://github.com/richardsondx/lean-northwest-territories-law/actions/workflows/lean.yml)

This repository contains a bilingual Lean structure and cross-reference model of the Northwest Territories Acts and regulations listed in the Government of the Northwest Territories legislation catalogue. It uses official GNWT consolidation PDFs as input. It has no rules layer and is not an official publication or statement of law.

## Build status

The corpus generator, independent golden corpus, targeted model audit, independent position verifier, and core Lean build pass. All 33 instrument shards and 90 reference-proof shards pass `python3 tools/check_shards.py`; CI checks every proof shard on the pushed HEAD, one shard per matrix job, then rejects prohibited proof escapes. The two largest proof theorems (the Business Corporations Act, 473 English and 456 French references) are checked in 60-reference chunks joined by a kernel lemma, because a single `decide` over either one killed the hosted CI runner; the published theorems keep their whole-instrument form. The independent verifier's recount and the judge's verdict are in [VERIFICATION.md](VERIFICATION.md).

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

Generated structural difference records: 131. Duplicate section designations within the same part or schedule context: 4,589. Named chapter mentions absent from the index: 7,394. These are reported as source-derived findings, not silently repaired. Full counts are in `results/counts.json` and the full generated records in `results/generated.json`. The fault lists are published one file per class: [dangling references, English](results/faults-dangling-en.csv) (3,073), [dangling references, French](results/faults-dangling-fr.csv) (3,411), [duplicate designations](results/duplicates.csv) (4,589), [structural differences](results/structural-differences.csv) (1,066 rows from 131 records), and [named chapters absent from the index](results/named-chapters-not-in-index.csv) (7,394).

## Method and verification

PDF pages are classified by layout before text is read. Side-by-side pages are split using word coordinates; whole-page English or French schedules and forms are classified separately. The independent golden corpus contains hand-read cases for bilingual structure, table references, part/schedule restarts, and language-specific page layouts. See `MODEL-AUDIT.md` for its targeted raw-PDF audit and `tools/check_golden.py` for reproducible golden checks.

`tools/verify_positions.py` independently rebuilds the English and French indexes and checks every stored reference position and dangling flag. `Gen/Proofs/` contains Lean theorems checking the generated dangling-reference list per instrument. `tools/check_shards.py` compiles the 33 instrument modules and 90 reference-proof shards one at a time. CI runs one reference-proof shard per matrix job with `max-parallel: 1`, then rejects prohibited proof escapes.

`tools/measure_records.py` is the verifier's measurement tool. It recounts every reference and dangling flag from `results/generated.json`, publishes the fault lists above, and writes three seeded measurement records: a record-precision sample (seed 20261212, `results/precision.json`), a fault-list composition classification (seed 20261213, `results/fault-composition.json`), and an inverse measurement over external references (seed 20261214, `results/inverse.json`). The composition is exact for the whole list: of the 6,484 dangling references, 5,768 point at a section that is absent, 616 at a part that is absent, and 100 at an instrument outside this corpus. Of the 8,582 external references, 8,482 name another instrument in this corpus, and 7,631 of those targets are present, so those citations are sound and correctly absent from the dangling lists.

## Limits

- The catalogue contains 98 PDFs linked from a general documents area without `.a` or `.rN` type suffixes. They are retained in the inventory; source classification uses catalogue metadata rather than filename suffix alone.
- Page split audit classes include 687 pages with no extractable text, 861 pages with a word centered on the language gutter, 20 sparse pages with ambiguous language, and one wide page with ambiguous language. Ambiguous-language pages are recorded in the audit data and omitted from that page's language-specific parsed lines; the inventory itself is not dropped.
- The 687 no-text pages cannot contribute text-derived sections or references. Scanned or otherwise textless material may therefore be incomplete.
- The model audit is targeted, not a manual review of all 806 instruments. Related-provisions, amendments-not-in-force, and historical-note attribution rules were not testable because the corpus scan found no matching blocks.
- External statutes outside the catalogue remain external and are marked dangling when no position can be established in this corpus. The dangling list includes these, as well as unresolved in-corpus references.
- The inverse direction cannot be measured from the generated records: an internal citation whose citing text names another instrument would be checked against the wrong instrument, and the records carry no citing text, so no count of that class exists here. The measured inverse record (`results/inverse.json`) covers the direction the records can decide, external citations against in-corpus targets.
- Record precision (`results/precision.json`) measures the generated records against the rebuilt index. It does not measure extraction precision against the source PDFs; the records carry no citing text, and PDF extraction is covered by the targeted model audit, not by a corpus-wide hand-judged sample.
- The generated files reflect the catalogue and consolidations fetched for this run. The GNWT updates consolidations, so regenerate before relying on a newer text.

The source licence and disclaimer are recorded verbatim in [LICENSE-NOTE.md](LICENSE-NOTE.md). Reproduction instructions are in [REPRODUCE.md](REPRODUCE.md); project scope is in [CHARTER.md](CHARTER.md).

## Branding

- [assets/flag.svg](assets/flag.svg): the flag of the Northwest Territories at its 1:2 proportions (source: Wikimedia Commons, File:Flag of the Northwest Territories.svg, public domain)
- [assets/flag.png](assets/flag.png): the flag rendered as a raster
- [assets/banner.svg](assets/banner.svg) and [assets/banner.png](assets/banner.png): the social banner, 1280 by 640, the flag beside a clean text wordmark
- [assets/favicon.svg](assets/favicon.svg): the small mark, the flag's geometry

## License

Code: MIT, see [LICENSE](LICENSE). The law itself is Northwest Territories enactments, usable under the Government of the Northwest Territories terms recorded in [LICENSE-NOTE.md](LICENSE-NOTE.md).

## Contributing

Corrections are welcome. A correction means someone checked the work, and the system improves. If you find something, message the maintainer or open an issue.

- Report a defect: open an issue naming the instrument, the section, what this repo says, and what the official text says, with a link to the official text.
- Fix the generator: changes go in `tools/`, never in the generated files. The golden corpus has to pass, and a fix that closes a misread class needs a new golden case.
- Verify the work: an independent recount, a model-audit finding, or an outside judge verdict, filed with its evidence.

The full guide is [CONTRIBUTING.md](CONTRIBUTING.md).

## Project records

- [CHARTER.md](CHARTER.md): the scope, the completion criteria, and the run record of this build
- [MODEL.md](MODEL.md): the modelling assumptions register
- [MODEL-AUDIT.md](MODEL-AUDIT.md): the targeted model audit
- [VERIFICATION.md](VERIFICATION.md): the independent verifier's recount and the judge's verdict
