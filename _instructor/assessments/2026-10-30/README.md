# October 30, 2026 instructor assessment batches

24 active PDFs, each containing 20 versions and matching keys (480 versions total). The MATH 101 Chapters 6–7 unit test was canceled December 1, 2026 and removed from the active inventory. MATH 101 Unit 3, final, and shared diagnostic batches were revised for the current scope: polynomial division replaces Unit 3 radical analysis, and a linear system replaces cumulative radical-function analysis. Radical-equation variants from 2.6 remain eligible.

**TSM final ordering audit - November 20, 2026:** The existing `98-final` and `99-final` batches shuffle question positions and are not certified for official-final use. The required instructor-approved ten-position maps are absent from the specifications and must be supplied before correcting these PDFs. See TSM Test Specifications section 23. The exporter now stops before any write when an official TSM final is requested without its map; the verifier also refuses to certify it. Existing questions and identifiers have been preserved pending that information. Practice finals and diagnostics may retain randomized order.

| Course | Unit tests | Diagnostic | Final | PDFs |
|---|---:|---:|---:|---:|
| TSM 098 | 4 | 1 | 1 | 6 |
| TSM 099 | 5 | 1 | 1 | 7 |
| MATH 101 | 3 | 1 | 1 | 5 |
| MSC 201 | 4 | 1 | 1 | 6 |

Print US Letter at actual size, duplex, **long-edge flip**. Each student test and key begins on a front side. Blank padding is intentional, including at the end of each packet. Remove instructor-key sheets before distributing student tests.

The five-digit number at the upper right of each student test matches the large centered number on its key. Key columns retain the exact vertical positions of the corresponding student pages. Statistics keys align each correct letter with the printed position of that specific option.

`manifest.json` lists the PDFs and their page counts. The adjacent JSON records preserve exact questions, choices, answers, seeds, identifiers, and geometry for reproduction. No course navigation or student resource page links to this directory. The repository is public, so these files remain accessible to anyone browsing it.

The presentation requirements are maintained in `docs/test-presentation.md` and referenced by each course's assessment specifications. Generate batches with `python scripts/export_assessment_batches.py`; use `--only ASSESSMENT` for a single set and `--reformat` to preserve the saved questions and identifiers while rebuilding layout. Validate and render with `python scripts/verify_assessment_batches.py --render`.
