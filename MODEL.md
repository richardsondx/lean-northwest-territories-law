# Generator modelling assumptions

This file records what the PDF generator assumes. An assumption counts as tested only when a hand-authored golden case exercises it or the independent model audit addresses it. Untested assumptions remain open; generated results do not establish that the source was interpreted correctly.

## Source and corpus

- S1. The official source is the GNWT Department of Justice, Legislation Division's consolidated legislation catalogue and its linked official PDFs. Catalogue records are captured in `sources/catalogue.json` before PDF retrieval.
- S2. The current catalogue lists 807 PDF records. The `Complete List of Acts` PDF is an index, not an instrument. It is excluded from the law model and retained in the source inventory.
- S3. Most PDFs use `.../<base>.a.pdf` for an Act and `.../<base>.rN.pdf` for a regulation or delegated instrument. Some use a `_0` revision suffix. Ninety-eight catalogue records link to official PDFs under `/sites/default/files/documents/` without a type suffix. Their instrument type is provisionally inferred from the catalogue title and is an explicit source-path exception class; do not silently omit them.
- S4. The GNWT says consolidations are for convenience only and are not an official statement of law. They may be out of date. The model records the PDF and retrieval date but does not claim legal authority or currency. See `LICENSE-NOTE.md`.

## Bilingual PDF layout

- L1. Run Poppler `pdftotext -bbox` to obtain positioned word boxes. The layout stage classifies page mode from coordinates before assembling any line text.
- L2. For a side-by-side page, assign each complete word to English or French by its horizontal centre relative to the page midpoint. Do not cut words at the centre. On the sampled 612-point letter PDFs, English is on the left and French on the right. The midpoint is derived from each page's width, not hard-coded to 306 points.
- L3. Some bilingual PDFs switch after the body to whole-page English and French counterparts in schedules or forms. Detect wide-page mode from word-box coordinates, then use language cues to assign the entire page. A page whose language remains ambiguous is emitted as an extraction fault and is not included in either language's structural record. Strong whole-page language evidence can resolve pages whose tables make the coordinate pattern resemble two columns.
- L4. A wordless page may be a blank page or a scanned page. The generator records it as `no-extractable-text`; an independent review must distinguish those cases before declaring coverage complete. Blank pages do not create law structure.
- L5. Page headers, footers, amendment tables, forms, and schedules can use layouts other than the body. The current page-mode classifier is a hypothesis. Corpus-level failure classes and counts come from generated files and must be reviewed by the model auditor.

## Structure and identity

- B1. A section is identified by its printed part/schedule context plus label. Numbering can restart within a schedule or within a part of a schedule; labels alone are never unique keys.
- B2. Split combined and ranged section designations in both languages before English/French comparison. For example, `114 to 118` and `114 à 118` become the same individual labels. Non-enumerable ranges remain literal and are reported for review.
- B3. Parts and schedules are explicit contexts. A part heading does not imply a numbering restart unless the following printed designations establish one.
- B4. Part headings are separately indexed so citations to Part I/II resolve by position. Subdivision kind and the source's exact marker form are retained separately. Explicit tables, fee lists, and form numbering are not treated as legal section identities; references in printed table headings are retained with a table label and no source-section position.
- B5. A duplicate section designation is reported only when the full context and label match. Duplicate designations in different parts or schedules are not duplicates.
- B6. The source's named chapter/index material is compared with instrument names and chapter identifiers in the generated source inventory. A named chapter absent from that index is a fault; an index fault is not itself a proved dangling cross-reference.

## Reference attribution and proof

- R1. References in a `Related Provisions` / `Dispositions connexes` block belong to the instrument named by that block, not the host instrument.
- R2. References in an `Amendments Not in Force` / `Modifications non en vigueur` block belong to the instrument whose future amendments are being reproduced, not the host instrument.
- R3. References in a `Historical Note` / `Note historique` block belong to the instrument whose history the block records, not the host instrument.
- R4. References in ordinary operative text belong to the host instrument unless the source explicitly establishes a different block attribution.
- R5. References located in tables are a separate class and are not mixed with body references.
- R6. Reference targets are represented by positions in the generated language-specific instrument, part, or section arrays. Lean checks each claimed position and proves the dangling-reference list exactly for that generated input. This proves the checker result, not that PDF extraction or reference recognition is semantically complete.

## Scope and current gaps

- No rules layer is generated.
- The hand-authored corpus includes Adoption Act and Adoption Regulations body structures, repeated schedule identities in the Petroleum Lands Royalty Regulations, and table references in the Property Assessment Regulations. It includes an explicit text-layer absence search for related-provisions, amendments-not-in-force, and historical-note headings; image-only pages are outside that finding.
- Whole-page English/French schedules and forms occur within otherwise side-by-side PDFs. A uniform two-column split is invalid; page-mode classification is required.
- Counts remain generation statistics until the independent verifier and separate model audit pass. Ambiguous page-language records, unresolved cross-references, and structural differences remain visible in result files.
