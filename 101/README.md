# MATH 101 course materials

Open `../index.html` to choose class slides, homework, or practice tests under your course. Open `class-slides.html` for the 40 section PDFs aligned to OpenStax **College Algebra 2e**. The course contains 844 portrait discussion pages.

Current requirements follow `course-schedule.md` and the dated `schedule.html`. Section 5.7 is not assigned this quarter and is excluded from homework and assessments. Application resources 2.3, 4.2, 4.3, 6.7, and 6.8 remain optional references and are not scheduled or assigned. Section 2.4 introduces the imaginary unit, complex-number notation, and simplifying square roots of negative numbers (including non-perfect-square magnitudes) to prepare for the quadratic formula in 2.5. It excludes complex-number operations, powers-of-i exercises, conjugates, and quadratic-factor exercises.

Each page contains one definition, concept, or problem with a focused question. All prompt content stays in the upper half of US Letter portrait pages; the lower half is clear for pen annotations. The instructor provides explanations and worked solutions.

## Assessment specifications

- [Three active unit-test specifications](unit-test-specifications.md): five main questions per test, 20 points each, 100 points total, designed for 30 minutes. The three tests cover Chapters 1–2, Chapters 3–4, and Chapter 5 through 5.6. Chapter 5 includes polynomial division in place of radical-function analysis. Chapters 6–7 retain homework and final-exam coverage without a separate unit test.
- [Cumulative diagnostic/final specifications](final-exam-specifications.md): ten required problem families, 10 points each, 100 points total. Every form includes a 7.1 linear system in place of 5.7 radical-function analysis; radical equations from 2.6 remain eligible.
- Tests cover strictly algebraic content, including graphs. Word problems and applications are classroom activities/labs, including application exercises inside otherwise tested sections.

## Editing and rebuilding

Edit the appropriate `slides/source/chapter-NN.json`. From this course folder, run:

```bash
python -m pip install -r requirements.txt
python scripts/build_slides.py
```

To rebuild later chapters without changing the approved Chapter 1 PDFs:

```bash
python scripts/build_slides.py --chapters 2 3 4 5 6 7
```

The shared renderer is `../scripts/slide_builder.py`. It requires DejaVu Sans fonts in `/usr/share/fonts/truetype/dejavu` (Debian/Ubuntu package `fonts-dejavu-core`). For another platform, change `FONT_DIR` in the shared renderer. Formulas and charts remain vector graphics in the PDFs.

`slides/coverage.json` records the planned sections; builds reject missing or unexpected sections. `docs/slide-specifications.md` records the presentation preferences. Chapter coverage documents under `docs/` map textbook objectives and prerequisite connections, including the small amount of extra emphasis given to ideas needed later. Those instructor notes are not printed on the slides.

## Current-scope validation

From the repository root, run `python scripts/verify_math101_scope.py` to check all active instructor banks against their constructors, independently verify the new division and system answers, confirm homework and assessment scope, and check local links. Run `python scripts/verify_math101_practice_bundles.py --render` for the four practice bundles and PDF layout.

## Sources and reuse

Jay Abramson, *College Algebra 2e*, OpenStax, Rice University. [Access for free](https://openstax.org/books/college-algebra-2e/pages/1-introduction-to-prerequisites). Each index entry links to its corresponding source section.

Slides and their source content are shared under [Creative Commons Attribution-NonCommercial-ShareAlike 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Definitions are concise paraphrases; examples, questions, scenarios, and datasets are original classroom adaptations. Synthetic datasets are identified on new slides. These are not official OpenStax slides.

## Homework

Compact PDF homework assignments are linked from `homework.html`. See [the homework design and coverage map](homework/README.md) for priorities, topic groupings, editable sources, and rebuild instructions. Students work on separate paper and upload one best representative page in Blackboard.
