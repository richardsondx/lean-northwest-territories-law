# Independent model audit

Targeted audit of `results/generated.json` SHA-256 `147beaea558ca32596377ccf93741fe8a8c2117544a019af1a18cfbfe17673b9`, checked against raw official GNWT PDFs and current `MODEL.md`. Verified output has 806 instruments and schema `nwt-structure-1`; observed mtime 2026-12-11 10:36:23 America/Toronto. No generator or generated output was edited. The four golden fixtures are reported passing by `tools/check_golden.py`.

Page citations are physical PDF pages. This is a targeted audit of the prior parser cases, not an exhaustive review of all 806 instruments.

## Findings

| Area | Result | Evidence |
| --- | --- | --- |
| False three-digit sections | **PASS on checked cases** | Alcohol Ignition Interlock Device Program Regulations PDF pp. 11–12 prints ss. 12 and 13; 320.14/320.18 and 116.1/116.82/116.84 are citations within s. 12. Output no longer creates sections 320 or 116. Appeal and Review Fee Regulations PDF p. 3 has only ss. 1–2; citations to 116.8/116.3 and the $289 fee no longer create sections 116 or 89. A positive control in the Business Corporations Act confirms true s. 100 is still recognized on PDF p. 71. |
| Alberta Schedule endpoints | **PASS in both languages** | Property Assessment Regulations PDF p. 3 cites sections 1.180.000 to 1.180.050 of Alberta Schedule 1 in EN and FR. Output retains both endpoints in each language as external references to the Alberta Assessment Manual schedule. The external manual is outside the NWT instrument catalogue, so the target position is dangling. |
| Child Welfare predecessor and Act references | **PASS for checked references** | Adoption Act PDF p. 64 s. 77/77.1 retains the EN/FR Child Welfare headings. Section 77.2 cites Part I of the *Child and Family Services Act* and “any predecessor Act” / “loi antérieure”. EN and FR both resolve Part I to the *Child and Family Services Act* as external and non-dangling. The generic predecessor clause is not a uniquely named target, so no target is fabricated. |
| Adoption Regulations s. 75 attribution | **PASS in both languages** | On PDF p. 47, EN and FR references to Parts I/II target the *Child and Family Services Act*, and subsection 18(5) “of the Act” targets s. 18 in Part I of the *Adoption Act*. All are external and non-dangling in both language records. |
| Heading and definition-marker alignment | **PASS on checked cases** | Adoption Act PDF p. 15 s. 2/s. 3 captions match and remain separate in EN/FR. On pp. 12–14, `(registraire)` and `(Director)` are bilingual equivalents rather than subdivisions and do not appear as paragraph markers. |

## Verdict

**PASS for the requested targeted scope.** The named false sections are gone, both Alberta endpoints and the checked Child Welfare/Act references remain correctly attributed, and the previous bilingual heading and marker cases continue to match. This audit is limited to these cases and does not establish that every generated instrument is error-free.
