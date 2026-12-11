# Hand-authored golden corpus

This corpus was written by an independent reader directly from official GNWT PDFs. It was not made from generator output, and the author did not inspect generator code.

- [Adoption Act PDF](https://gnwt.ca/sites/default/files/legacy_justice/files/legislation/adoption/adoption.a.pdf), 64 pages.
- [Adoption Regulations PDF](https://gnwt.ca/sites/default/files/legacy_justice/files/legislation/adoption/adoption.r1.pdf), 95 pages.

`manual-corpus.json` records hand-read English/French section labels, part context, subdivision markers, paragraph and cross-reference examples, the cover amendment-history block, schedules, forms, repeated section numbers in multiple contexts, and table references. The Adoption Act paired structural rows were checked against the two printed language columns. The Act body is side-by-side: words are assigned to English or French by page coordinates before line assembly. Its recurring columns occupy approximately x=72–306 pt and x=306–540 pt on 612 pt wide pages; long words can reach the gutter, so the whole word is assigned by its horizontal center. Page 2 is blank in both Adoption PDFs. The handwritten pairs include the interpretation heading and sections 1–3 before Part I, Part I beginning at section 4, and Part II/III transitions at sections 45 and 49.

The Adoption Regulations' body is side-by-side, but its schedules do not all share that layout. PDF pages 50–51 hold Schedule A/Annexe A; pages 52–53 hold Schedule B Form 1/Annexe B Formule 1. English and French counterparts are printed on separate language pages. The remaining forms continue in that format. A reader must classify these pages by layout and language before applying any column split; treating a French-only annex as a two-column page would lose or misclassify text.

## Additional official instruments

The side-by-side *Petroleum Lands Royalty Regulations* (`src-data/pdfs/0550-petroleum-resources.r3.pdf`) supplies a true repeated statutory section label in separate contexts. Section 1 appears in the body on PDF p. 3 (EN “In these regulations”; FR “Les définitions qui suivent s’appliquent au présent règlement”), in Schedule A on p. 22 (heading EN “SCHEDULE A (Subsection 1(1) and Schedule B”; FR “ANNEXE A (paragraphe 1(1) et annexe B”), and in Schedule B on p. 27 (heading EN “SCHEDULE B (Subsection 1(1))”; FR “ANNEXE B (paragraphe 1(1))”). Each schedule has its own section 1; the schedule heading is necessary context for interpreting that label.

The *Property Assessment Regulations* (`src-data/pdfs/0577-property-assessment-and-taxation.r4.pdf`) gives table-reference cases. Schedule B Table 1 is on PDF pp. 28–29: EN heading “Table 1 (Subsection 22(2))” and FR “Tableau 1 [paragraphe 22(2)]”. Schedule B Table 3 on the same pages cites section 24 / article 24. Schedule C Table 1 on pp. 30–31 cites paragraph 3(3)(b) / alinéa 3(3)b). The JSON records short row evidence alongside the headings; row labels are table data, not section labels. These schedules are language-separated across pages, so the paired evidence cites both page numbers.

The Adoption Act hand-records the transitional cases on PDF p. 64 (printed p. 62): s. 77.1 has English paragraphs (a)–(b), while its French counterpart is continuous prose without printed markers; s. 77.2 has English paragraphs (a)–(c), including subparagraphs (i)–(ii) under (a), and French paragraphs a)–c); ss. 78–79 are repealed without subsections. The `(8)` in each repeal citation is amendment history, not a subdivision.

## Coverage limits

The corpus has direct examples for numbered fee items, forms, and table references. The current output model does not yet preserve fee and form bodies as row/form structures; these examples test that they remain distinct from numbered legal sections. Related Provisions, Amendments Not in Force, and Historical Note remain corpus-wide text-layer absence findings, as documented below.

## Full-corpus note-heading search

The note-block scan covers all 806 official PDFs downloaded under `src-data/pdfs/`; the 807th catalogue record is the “Complete List of Acts” inventory, not a law instrument PDF. I ran `pdftotext -layout` directly on every raw PDF, obtaining 806 non-empty text-layer files with no extraction command failures. I searched every extracted file, case-insensitively, for anchored heading lines matching `RELATED PROVISION(S)` / `DISPOSITIONS CONNEXES`, `AMENDMENT(S) NOT IN FORCE` / `MODIFICATION(S) NON EN VIGUEUR`, and `HISTORICAL NOTE` / `NOTE HISTORIQUE`. Each search returned zero hits. Accordingly, this corpus records an explicit full-corpus absence finding for these exact heading forms rather than a fabricated example. This search did not OCR image-only pages; the absence finding is limited to the searchable text layers.
