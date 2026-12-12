# Verification record: Lean Northwest Territories Law

Close-out, Dec 12, 2026. This file holds the independent
verifier's recount and the judge's verdict on the CHARTER
completion criteria. The verifier and the judge each worked
in a fresh context; neither is the generator's author.

## Independent verifier: PASS on all items

The verifier recomputed from `results/generated.json` with
its own code (`tools/measure_records.py`, written for this
close-out; it shares no code with `tools/generate.py`).

1. Counts recount: PASS. Recounted from the generated
   records: 806 instruments (239 Acts, 567 regulations),
   each in English and French; sections 27,352 English and
   27,627 French; subdivisions 109,735 English and 108,169
   French; references 22,115 English and 23,178 French;
   dangling references 3,073 English and 3,411 French;
   duplicates 4,589; structural difference records 131;
   named chapters absent from the index 7,394. Every number
   matches `results/counts.json` exactly.
2. Dangling flags: PASS, exact. The verifier recomputed the
   resolution of all 45,293 references against indexes it
   rebuilt from the stored sections and parts. Every stored
   dangling flag matches the recomputation; there were no
   discrepancies. The repo's own position verifier
   (`tools/verify_positions.py`) was also run at close-out
   and returned PASS with the same totals.
3. Fault lists: PASS. The verifier published the fault
   lists from the generated records, one CSV per class, and
   the row counts match the counts file: dangling English
   3,073, dangling French 3,411, duplicates 4,589,
   structural differences 1,066 rows from 131 records,
   named chapters absent from the index 7,394.
4. README agreement: PASS. Every headline number in
   README.md matches `results/counts.json` and the CSV row
   counts, including the fault-list composition printed in
   the Method section (5,768 section-absent, 616
   part-absent, 100 outside-corpus, of 6,484 dangling).
5. Build: PASS on the recorded evidence. `results/build-log.txt`
   records the library build and all 33 instrument shards
   and 90 reference-proof shards at exit 0, checked one at a
   time. Tree grep at close-out: no `sorry`, no
   `native_decide`, no Mathlib import in any `.lean` file.
   CI on the pushed HEAD is recorded in the judge section
   below.
6. Golden corpus: PASS. The verifier ran
   `tools/check_golden.py` itself: 4 of 4 cases pass
   (Adoption Act, Adoption Regulations, Petroleum Lands
   Royalty Regulations, Property Assessment Regulations).
7. Measurements: PASS, with their limits stated. Record
   precision (seed 20261212): a stratified sample of 200
   extracted references, 50 per language-by-kind stratum,
   checked against the rebuilt index; 200 of 200 records
   check out. This measures record accuracy against the
   index, not extraction precision against the PDFs; the
   records carry no citing text, and the README says so.
   Fault-list composition (seed 20261213): exact for the
   whole list, with a seeded sample of 200 as the published
   spot-check (178 section-absent, 22 part-absent).
   Inverse measurement (seed 20261214): of 8,582 external
   references, 8,482 name another instrument in this corpus
   and 7,631 of those targets are present; the seeded
   sample of 100 from that pool found 85 would-resolve. The
   direction the records cannot decide (an internal citation
   whose citing text names another instrument) is named as
   a limit in the README.

## The CI failure and its fix

The first close-out audit (Dec 11, 2026) found CI was not
green on HEAD 0594932: proof jobs 5 and 6, the single
`decide` theorems for the Business Corporations Act (473
English and 456 French references), died with exit code
143 and a runner shutdown signal, at about 45 seconds into
the shard check. A re-run of the failed jobs on Dec 12
failed the same way at the same place, so the failure is in
the proof, not the runner host.

The fix, commit 60ff59e: `tools/build_shards.py` now emits
chunk theorems over 60-reference slices for any
single-language proof above 440 references (the largest
runner-verified single theorem is 438), joined by the new
kernel lemma `danglingReferencesAt_append` in
`NorthwestTerritoriesLaw/Basic.lean`. The lemma states that
the dangling check distributes over array append; its proof
is `Array.filter_append` from Lean core. The published
theorems `check_en_i0062` and `check_fr_i0062` keep their
whole-instrument statements. A regeneration diff confirmed
only `Gen/Proofs/Shard005.lean` and `Gen/Proofs/Shard006.lean`
change; every other generated file is byte-identical. The
assembly pattern (split identity by `decide`, append
distribution, chunk theorems, closing `decide`) was
validated on a synthetic corpus before the fix was pushed.

## Judge: COMPLETE

An independent judge ruled on the build at commit
60ff59e9b63dbd2ac56bc6413c8013b15725b40f, in a fresh
context, on the CHARTER completion criteria, checking the
evidence itself (including the GitHub API record and its
own row counts and greps). Per criterion:

- Source-driven generator: PASS. MODEL.md records the
  source, the catalogue capture, and the assumptions;
  LICENSE-NOTE.md records the GNWT terms verbatim.
- Scope (structure and reference-proof layers, no rules
  layer): PASS.
- Every in-scope instrument in both languages: PASS (806
  instruments; the one excluded catalogue record, the
  Complete List of Acts index PDF, is named in MODEL.md
  as an index, not an instrument).
- Generated results and counts committed: PASS. The
  judge's own recounts agree (22,115 + 23,178 = 45,293
  references; 3,073 + 3,411 = 6,484 dangling).
- Fault lists published, one file per class: PASS. The
  judge counted the rows itself; every file matches
  counts.json and the README.
- Golden corpus: PASS (4 of 4 on the verifier's own run).
- Model audit: PASS for its targeted scope, with its
  limit stated in MODEL-AUDIT.md and repeated in the
  README.
- Independent verifier: PASS (the recount in this file).
- Lean core only, pinned, no escapes: PASS. The judge's
  own grep found no `sorry`, no `native_decide`, and no
  Mathlib import; the CI escapes job is green.
- All shards pass: PASS on the build log and on CI.
- CI green on the pushed HEAD: PASS. Run 49012542157 on
  60ff59e is completed success: prepare, all 90 proof
  shard jobs, and escapes, 92 check runs, all success.
- The CI fix does not weaken the check: PASS. The judge
  read the lemma and Shard005 itself. The published
  theorem statements are unchanged; the chunk theorems
  are plain `decide`; the join is the proved lemma
  `danglingReferencesAt_append`. Only the size of each
  `decide` step changed.
- Measurements honestly scoped: PASS. The judge
  recomputed the composition (5,768 + 616 + 100 = 6,484)
  and confirmed the README claims match the scope each
  measurement's method text states, and that the
  unmeasurable inverse direction is named as a limit.
- The Dec 11 audit gaps: PASS, each closed (this file,
  the fault lists, the three measurement records with
  seeds 20261212, 20261213, 20261214, CONTRIBUTING.md,
  the MIT LICENSE, and the assets/ branding set).

The judge directed that `results/status.json` be updated
in the close-out commit to the state it now carries:
buildState complete, judge verdict COMPLETE at 60ff59e,
replacing the stale verdict that cited prior commit
1914ef3.

Overall verdict: COMPLETE, covering the build at commit
60ff59e9b63dbd2ac56bc6413c8013b15725b40f. Following the
Ontario pattern, the close-out commit that carries this
verdict completes the final criterion, that the judge
verdict is recorded on the pushed HEAD. The record may
claim completion, the counts above, proved dangling lists
for the generated records, and the three measurements at
their stated scope. It may not claim extraction precision
against the source PDFs, a corpus-wide manual review, a
count for the unmeasurable inverse direction, or that the
consolidations are an official statement of law; the
README claims none of those.
