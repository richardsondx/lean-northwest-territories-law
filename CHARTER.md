# Steward charter: Lean Northwest Territories Law

## Approved scope

Build the structure and reference-proof layers for Northwest Territories Acts and regulations from the official Government of the Northwest Territories consolidated PDFs. Model English and French separately, including sections, subdivisions, part and schedule context, and position-based cross-references. Shard generated Lean under `Gen/`. Publish proved dangling-reference findings and fault lists for duplicate section designations within a part/schedule context, named chapters absent from the index, and English/French structural differences. No rules layer.

## Source and publication gate

Official source: GNWT Department of Justice, Legislation Division, [Legislation and Legislative Publications](https://www.justice.gov.nt.ca/en/legislation/). The current copyright notice permits legislative material in consolidations to be used for non-commercial purposes without permission if accurately reproduced and attributed to the Government of the Northwest Territories. See [LICENSE-NOTE.md](LICENSE-NOTE.md). The GNWT says its consolidations are for convenience only and are not an official statement of law.

## Completion criteria

Completion requires a source-driven generator, a hand-written golden corpus authored separately from the generator, an independent verifier, a separate model audit from raw official PDFs, and an independent judge. Lean uses core only, pinned to Lean 4.23.0 / Lake 5.0.0, with no Mathlib, `sorry`, or `native_decide`. Heavy builds and shards are checked sequentially.

The run is complete only when every in-scope instrument is represented in both languages, generated results and counts are committed, all shards pass, golden corpus and model audit pass, independent verifier and judge record verdicts, and CI is green on the pushed HEAD.

## Run record

- Claim: https://github.com/richardsondx/lean-canadian-law/issues/250
- Target repository: https://github.com/richardsondx/lean-northwest-territories-law
- State: build started; corpus, extraction model, verification, and CI are pending.
