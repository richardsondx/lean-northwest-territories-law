# Reproduce the Northwest Territories structure build

The source materials are official GNWT consolidation PDFs. They are downloaded into ignored `src-data/pdfs/`; raw PDFs are not committed. The checked-in catalogue and retrieval manifest record the exact official URL and file digest for each source.

## Requirements

- Lean 4.23.0 and Lake 5.0.0 (`lean-toolchain` pins Lean).
- Python 3 standard library.
- Poppler tools, including `pdftotext` with `-bbox` support.
- Git and network access to official GNWT PDF URLs in `sources/catalogue.json`.

## Full sequential build

```sh
./tools/build-all.sh
```

The script downloads the official PDFs at a modest rate, classifies page layout from word coordinates before assembling language lines, generates the bilingual structure/reference records and counts, compares the hand-authored golden cases, emits Lean directory shards and reference-weighted proof shards, builds the library, then checks every shard sequentially.

The Lean checker proves that each generated reference either resolves to the indexed target position or is listed in that instrument's `expectedDangling` array. Proof files are grouped in catalogue order up to a 600-reference target to limit the size of each kernel check. The expected lists are emitted from the source-derived corpus; the independent verifier and golden checks separately audit extraction quality.

## Individual stages

```sh
python3 tools/download_sources.py
python3 tools/generate.py
python3 tools/check_golden.py
python3 tools/build_shards.py
lake build NorthwestTerritoriesLaw
python3 tools/check_shards.py
```

The GNWT terms allow non-commercial use of consolidation material if accurately reproduced and attributed. The consolidations are for convenience and are not an official statement of law. See [LICENSE-NOTE.md](LICENSE-NOTE.md) before using generated data.
